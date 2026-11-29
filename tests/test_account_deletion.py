import uuid

import pytest
from sqlalchemy import select


def test_owner_blocks_without_partial_changes(db, make_user, make_group):
    from app.services.account_deletion_service import anonymize, OwnershipConflict
    user = make_user('private@example.com')
    user.tupa_user_id = str(uuid.uuid4())
    db.commit()
    member = make_user('member@example.com')
    group = make_group(owner=user, members=[member])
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


def test_explicit_transfer_unblocks_deletion(db, make_user, make_group):
    from app.services.group_service import transfer_ownership
    from app.services.account_deletion_service import anonymize
    user = make_user('owner@example.com')
    member = make_user('member@example.com')
    foreign = make_user('foreign@example.com')
    subject = str(uuid.uuid4())
    user.tupa_user_id = subject
    db.commit()
    group = make_group(owner=user, members=[member])
    assert not transfer_ownership(db, group.id, user, foreign.id)
    assert transfer_ownership(db, group.id, user, member.id)
    assert anonymize(db, subject) == 204
    assert group.owner_id == member.id


def test_failure_rolls_back_all_changes(db, make_user, monkeypatch):
    from app.services.account_deletion_service import anonymize
    user = make_user('private@example.com')
    subject = str(uuid.uuid4())
    user.tupa_user_id = subject
    db.commit()
    original = db.commit
    def failure():
        raise RuntimeError('synthetic failure')
    monkeypatch.setattr(db, 'commit', failure)
    with pytest.raises(RuntimeError):
        anonymize(db, subject)
    monkeypatch.setattr(db, 'commit', original)
    db.refresh(user)
    assert user.email == 'private@example.com' and user.is_active
    assert user.tupa_user_id == subject


def test_financial_history_is_unchanged(db, make_user, make_group):
    from datetime import datetime, timezone
    from app.models import Execution, ExecutionItem
    from app.services.account_deletion_service import anonymize
    owner = make_user('owner@example.com')
    user = make_user('private@example.com')
    subject = str(uuid.uuid4())
    user.tupa_user_id = subject
    db.commit()
    group = make_group(owner=owner, members=[user])
    execution = Execution(group_id=group.id, created_by=user.id, is_standalone=True,
                          scheduled_date=datetime.now(timezone.utc), status='finished', budget=150)
    db.add(execution);db.flush()
    item = ExecutionItem(execution_id=execution.id, name='Arroz', planned_quantity=2,
                         purchased_quantity=2, unit_price=12.5, is_completed=True, version=3)
    db.add(item);db.commit()
    before = {column.name:getattr(item,column.name) for column in item.__table__.columns}
    anonymize(db, subject)
    db.refresh(item);db.refresh(execution)
    assert before == {column.name:getattr(item,column.name) for column in item.__table__.columns}
    assert execution.created_by == user.id and execution.budget == 150


def test_single_member_group_is_deleted_with_account(db, make_user, make_group):
    from app.services.account_deletion_service import anonymize
    user = make_user('single@example.com')
    subject = str(uuid.uuid4())
    user.tupa_user_id = subject
    db.commit()
    group = make_group(owner=user)
    assert anonymize(db, subject) == 204
    db.refresh(group)
    assert group.deleted_at is not None
    assert group.members == []


def test_mixed_groups_roll_back_single_group_when_shared_owner_blocks(db, make_user, make_group):
    from app.services.account_deletion_service import anonymize, OwnershipConflict
    user = make_user('single@example.com')
    member = make_user('member@example.com')
    subject = str(uuid.uuid4())
    user.tupa_user_id = subject
    db.commit()
    single = make_group(name='Single', owner=user)
    make_group(name='Shared', owner=user, members=[member])
    with pytest.raises(OwnershipConflict):
        anonymize(db, subject)
    db.refresh(single)
    assert single.deleted_at is None and user.is_active
