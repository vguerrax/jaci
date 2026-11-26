"""Contratos autenticados da jornada LGPD, sem credenciais na fila offline."""
from uuid import UUID
from app.config import get_settings
from app.services import tupa_auth_service as tupa, access_session_service as sessions
from app.services.password_service import PasswordFlowError


async def request(db, user, reference, *, ticket_id=None, create=False, cancel=False, group_confirmation=""):
    if create:
        import hmac
        from app.services.account_deletion_policy import group_impact, confirmation_value
        single, blocked = group_impact(db, user.id)
        if blocked:
            raise PasswordFlowError("Transfira a propriedade dos grupos com outros membros antes de solicitar a exclusão.", 409)
        if single and not hmac.compare_digest(group_confirmation, confirmation_value(user.id, single)):
            raise PasswordFlowError("Confira e confirme os grupos que serão excluídos junto com sua conta.", 409)
    settings = get_settings()
    if settings.auth_mock:
        raise PasswordFlowError('Operação indisponível na autenticação simulada.', 501)
    if not settings.session_guard_enabled:
        raise PasswordFlowError('Ative a sessão protegida para gerenciar a exclusão.', 503)
    access = sessions.access_token_for_user(db, reference, user.id)
    headers = {'Authorization':'Bearer '+access}
    try:
        if create:
            existing = await request(db, user, reference)
            active = next((entry for entry in existing if entry.get('status') in {'open','in_progress','waiting'}), None)
            if active:
                return await request(db, user, reference, ticket_id=active['id'])
            result = await tupa._request('POST', '/requests', headers=headers,
                json={'product_id':settings.tupa_product_id, 'type':'account_deletion'})
            UUID(result['id'])
            if result.get('user_id') != user.tupa_user_id or result.get('product_id') != settings.tupa_product_id:
                raise ValueError()
            return result
        if ticket_id:
            ticket_id = str(UUID(ticket_id))
            ticket = await tupa._request('GET', '/requests/'+ticket_id, headers=headers)
            if (ticket.get('type') != 'account_deletion' or ticket.get('user_id') != user.tupa_user_id
                    or ticket.get('product_id') != settings.tupa_product_id):
                raise PasswordFlowError('Solicitação não encontrada.', 404)
            if cancel:
                return await tupa._request('POST', '/requests/'+ticket_id+'/cancel', headers=headers)
            return ticket
        tickets = []
        page = 1
        while True:
            batch = await tupa._request('GET', '/requests', headers=headers, params={'page':page, 'per_page':50})
            if not isinstance(batch, list):
                raise ValueError()
            tickets.extend(item for item in batch if item.get('type') == 'account_deletion')
            if len(batch) < 50:
                return tickets
            page += 1
            if page > 100:
                raise ValueError()
    except tupa.TupaError as exc:
        status = exc.status_code if exc.status_code in {400, 404} else 503
        raise PasswordFlowError('Não foi possível confirmar a operação no Tupã. Consulte o estado antes de repetir.', status) from None
    except (ValueError, TypeError, AttributeError, KeyError):
        raise PasswordFlowError('Resposta inválida do serviço de conta.', 503) from None
