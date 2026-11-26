from uuid import UUID
from fastapi import APIRouter, Depends, Form, Request
from fastapi.responses import RedirectResponse
from app.database import get_db
from app.dependencies import require_user
from app.templating import templates
from app.services import account_request_service as service
from app.services.password_service import PasswordFlowError

router = APIRouter(prefix='/auth/account', tags=['Conta'])


async def page(request, db, user, *, error=None, status=200, ticket=None):
    tickets = []
    if not error and not ticket:
        try:
            grant = getattr(request.state, 'auth_session', None)
            tickets = await service.request(db, user, grant.session_id if grant else None)
        except PasswordFlowError as exc:
            error, status = str(exc), exc.status_code
    from app.services.account_deletion_policy import group_impact, confirmation_value
    single, blocked = group_impact(db, user.id)
    return templates.TemplateResponse(request, 'pages/account_deletion.html',
        {'user':user, 'tickets':tickets, 'ticket':ticket, 'single_groups':single, 'blocked_groups':blocked,
         'group_confirmation':confirmation_value(user.id, single), 'error':error},
        status_code=status, headers={'Cache-Control':'no-store', 'Referrer-Policy':'no-referrer'})


@router.get('/deletion')
async def deletion_page(request: Request, db=Depends(get_db), user=Depends(require_user)):
    return await page(request, db, user)


@router.post('/deletion')
async def create_deletion(request: Request, confirmation: str = Form(''),
                          group_confirmation: str = Form(''),
                          db=Depends(get_db), user=Depends(require_user)):
    if confirmation != 'EXCLUIR':
        return await page(request, db, user, error='Digite EXCLUIR para confirmar.', status=400)
    try:
        grant = getattr(request.state, 'auth_session', None)
        ticket = await service.request(db, user, grant.session_id if grant else None, create=True, group_confirmation=group_confirmation)
        return RedirectResponse('/auth/account/deletion/'+str(UUID(ticket['id'])), status_code=303)
    except PasswordFlowError as exc:
        return await page(request, db, user, error=str(exc), status=exc.status_code)


@router.get('/deletion/{ticket_id}')
async def deletion_status(request: Request, ticket_id: UUID, db=Depends(get_db), user=Depends(require_user)):
    try:
        grant = getattr(request.state, 'auth_session', None)
        ticket = await service.request(db, user, grant.session_id if grant else None, ticket_id=str(ticket_id))
        return await page(request, db, user, ticket=ticket)
    except PasswordFlowError as exc:
        return await page(request, db, user, error=str(exc), status=exc.status_code)


@router.post('/deletion/{ticket_id}/cancel')
async def cancel_deletion(request: Request, ticket_id: UUID, db=Depends(get_db), user=Depends(require_user)):
    try:
        grant = getattr(request.state, 'auth_session', None)
        await service.request(db, user, grant.session_id if grant else None, ticket_id=str(ticket_id), cancel=True)
        return RedirectResponse('/auth/account/deletion/'+str(ticket_id), status_code=303)
    except PasswordFlowError as exc:
        return await page(request, db, user, error=str(exc), status=exc.status_code)
