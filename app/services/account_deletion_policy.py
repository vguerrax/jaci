"""Impacto e confirmação explícita antes de criar solicitação no provedor."""
import hashlib
import hmac
import json
from sqlalchemy import select
from app.models import Group, group_members
from app.services import access_session_service as sessions


def group_impact(db, user_id):
    groups = db.scalars(select(Group).join(group_members, Group.id == group_members.c.group_id)
        .where(group_members.c.user_id == user_id, Group.deleted_at.is_(None)).order_by(Group.id)).all()
    # Também considera ownership inconsistente sem membership do proprietário.
    owned = db.scalars(select(Group).where(Group.owner_id == user_id, Group.deleted_at.is_(None))).all()
    groups = {group.id: group for group in [*groups, *owned]}
    single, blocked = [], []
    for group in groups.values():
        others = db.scalar(select(group_members.c.user_id).where(
            group_members.c.group_id == group.id, group_members.c.user_id != user_id).limit(1))
        if others is None:
            single.append(group)
        elif group.owner_id == user_id:
            blocked.append(group)
    return sorted(single, key=lambda group:group.id), sorted(blocked, key=lambda group:group.id)


def confirmation_value(user_id, groups):
    if not groups:
        return ''
    payload = json.dumps([user_id, [(group.id, group.name) for group in groups]], ensure_ascii=False)
    return hmac.new(sessions._key(), ('jaci:delete-groups:'+payload).encode(), hashlib.sha256).hexdigest()
