import os

import httpx
import pytest
from sqlalchemy import select

from tests.helpers.tupa_password_stub import OWNER_SUBJECT
from tests.ui.helpers.data import ui_db_session


@pytest.fixture
def password_account():
    from app.models import User
    with httpx.Client(base_url=os.environ["JACI_PASSWORD_STUB_URL"], trust_env=False) as provider:
        provider.post("/_tests/reset").raise_for_status()
        with ui_db_session() as db:
            owner = db.scalar(select(User).where(User.email == "owner@example.com"))
            owner.tupa_user_id = OWNER_SUBJECT
            db.commit()
        yield provider


@pytest.fixture
def single_account_group(password_account):
    from app.models import Group, User, group_members
    from sqlalchemy import delete
    with ui_db_session() as db:
        owner = db.scalar(select(User).where(User.email == 'owner@example.com'))
        member = db.scalar(select(User).where(User.email == 'member@example.com'))
        shared = db.scalar(select(Group).where(Group.name == 'Casa A', Group.owner_id == owner.id))
        shared_id, owner_id = shared.id, owner.id
        shared.owner_id = member.id
        single = Group(name='Grupo individual para exclusão', owner_id=owner.id)
        db.add(single);db.flush()
        single_id = single.id
        db.execute(group_members.insert().values(user_id=owner.id, group_id=single.id))
        db.commit()
    try:
        yield
    finally:
        with ui_db_session() as db:
            db.get(Group, shared_id).owner_id = owner_id
            db.execute(delete(group_members).where(group_members.c.group_id == single_id))
            db.execute(delete(Group).where(Group.id == single_id))
            db.commit()
