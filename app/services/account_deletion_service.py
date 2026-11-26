"""Anonimização local transacional; nenhum callback ao provedor."""
import hashlib
import uuid
from sqlalchemy import delete, select, update
from app.models import User, Group, group_members, Notification, SyncConflictAudit, AccessSession
from app.models.deleted_identity import DeletedIdentity
from app.services.session_policy import utc_now


class OwnershipConflict(Exception):
    pass


def subject_hash(subject):
    from app.config import get_settings
    return hashlib.sha256(('jaci:deleted:'+get_settings().tupa_product_id+':'+str(subject)).encode()).hexdigest()


def anonymize(db, subject):
    key = subject_hash(subject)
    # Ordem de lock: sessões antes do usuário, igual ao guard (sessão -> usuário).
    user_id = db.scalar(select(User.id).where(User.tupa_user_id == subject))
    if user_id is None:
        return 204 if db.get(DeletedIdentity, key) else 404
    try:
        db.scalars(select(AccessSession).where(AccessSession.user_id == user_id)
                   .order_by(AccessSession.id_hash).with_for_update()).all()
        user = db.scalar(select(User).where(User.id == user_id).with_for_update().execution_options(populate_existing=True))
        if db.get(DeletedIdentity, key):
            db.rollback()
            return 204
        # Locks de todos os grupos envolvidos antes de reavaliar memberships.
        group_ids = select(group_members.c.group_id).where(group_members.c.user_id == user_id)
        db.scalars(select(Group).where((Group.id.in_(group_ids)) | (Group.owner_id == user_id))
                   .order_by(Group.id).with_for_update()).all()
        from app.services.account_deletion_policy import group_impact
        single, blocked = group_impact(db, user_id)
        if blocked:
            raise OwnershipConflict()
        for group in single:
            group.deleted_at = utc_now()
        member_groups = list(db.scalars(select(group_members.c.group_id).where(group_members.c.user_id == user_id)))
        db.execute(delete(group_members).where(group_members.c.user_id == user_id))
        db.execute(delete(Notification).where(Notification.user_id == user_id))
        # Notificações geradas incluem o ator como prefixo, antes da ação.
        for notification in db.scalars(select(Notification).where(Notification.group_id.in_(member_groups))):
            for identity in (user.name, user.email):
                if identity and any(notification.message.startswith(identity + action) for action in (' iniciou a compra ', ' finalizou ', ' alterou a compra ')):
                    notification.message = 'Usuário removido' + notification.message[len(identity):]
                    break
        # Auditoria mantém ocorrência/entidade/resolução, elimina snapshots livres.
        db.execute(update(SyncConflictAudit).where(SyncConflictAudit.user_id == user_id).values(
            local_state={}, remote_state=None, message='Dados pessoais removidos.'))
        db.execute(update(AccessSession).where(AccessSession.user_id == user_id).values(
            subject='', encrypted_tokens='', revoked_at=utc_now(), reason='account_deleted',
            version=AccessSession.version+1))
        user.email = 'removed-'+uuid.uuid4().hex+'@invalid.example'
        user.name = 'Usuário removido'
        user.tupa_user_id = None
        user.password_hash = None
        user.last_login_at = None
        user.is_active = False
        user.is_profile_complete = False
        db.add(DeletedIdentity(subject_hash=key, user_id=user_id))
        db.commit()
        return 204
    except Exception:
        db.rollback()
        raise
