import uuid

import pytest
from sqlalchemy import select


def test_owner_blocks_without_partial_changes(db, make_user, make_group):
    from app.services.account_deletion_service import anonymize, OwnershipConflict
    user = make_user('private@example.com')
    user.tupa_user_id = str(uuid.uuid4())
    db.commit()
    group = make_group(owner=user)
    with pytest.raises(OwnershipConflict):
        anonymize(db, user.tupa_user_id)
    db.refresh(user)
    assert user.email == 'private@example.com' and user.is_active
    assert group.owner_id == user.id


def test_member_anonymized_idempotently_without_removing_group(db, make_user, make_group):
    from app.services.account_deletion_service import anonymize
    from app.models import User, Group, group_members
    owner = make_user('owner@example.com')
    user = make_user('private@example.com')
    subject = str(uuid.uuid4())
    user.tupa_user_id = subject
    db.commit()
    group = make_group(owner=owner, members=[user])
    assert anonymize(db, subject) == 204
    assert anonymize(db, subject) == 204
    db.refresh(user)
    assert user.name == 'Usuário removido' and not user.is_active
    assert user.tupa_user_id is None and user.password_hash is None
    assert 'private' not in user.email
    assert db.get(Group, group.id).owner_id == owner.id
    assert db.scalar(select(group_members.c.user_id).where(group_members.c.user_id == user.id)) is None
    assert db.get(User, owner.id).is_active
    assert anonymize(db, str(uuid.uuid4())) == 404


def test_deleted_subject_cannot_be_recreated(db, make_user):
    from app.services.account_deletion_service import anonymize
    from app.services.auth_service import get_or_create_tupa_user
    from app.services.session_policy import SessionExpired
    user = make_user('private@example.com')
    subject = str(uuid.uuid4())
    user.tupa_user_id = subject
    db.commit()
    anonymize(db, subject)
    with pytest.raises(SessionExpired):
        get_or_create_tupa_user(db, subject, 'private@example.com')
