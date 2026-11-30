import time
import uuid

import pytest
from jose import jwt
from tests.helpers.tupa_password_stub import PRIVATE_PEM, PRODUCT_ID, OWNER_SUBJECT
from tests.test_password_http import password_client, csrf, login
from tests.test_password_recovery import password_environment


@pytest.fixture(autouse=True)
def callback_settings(password_environment, monkeypatch):
    from app.routers import internal_users
    from app.services import account_request_service
    monkeypatch.setattr(account_request_service, "get_settings", lambda: password_environment[0])
    monkeypatch.setattr(internal_users, "get_settings", lambda: password_environment[0])


def group_confirmation(page):
    import re
    match = re.search(r'name="group_confirmation" value="([^"]+)"', page.text)
    return match.group(1) if match else ''


def callback_token(**changes):
    claims = dict(sub=OWNER_SUBJECT, product_id=PRODUCT_ID, aud=PRODUCT_ID, iss='tupa',
                  type='deletion_callback', ticket_id=str(uuid.uuid4()), jti=str(uuid.uuid4()),
                  iat=int(time.time()), exp=int(time.time())+300)
    claims.update(changes)
    return jwt.encode(claims, PRIVATE_PEM, algorithm='RS256', headers={'kid':'password-test'})


@pytest.mark.parametrize('changes', [dict(aud='foreign'), dict(iss='foreign'), dict(type='access'),
    dict(exp=1), dict(product_id=str(uuid.uuid4())), dict(jti='invalid')])
def test_callback_rejects_invalid_claims(password_client, changes):
    client, _, user, _ = password_client
    response = client.delete('/internal/users/'+OWNER_SUBJECT,
        headers={'Authorization':'Bearer '+callback_token(**changes)})
    assert response.status_code == 401


def test_callback_owner_conflict_and_missing_auth(password_client, db, make_user):
    client, _, user, _ = password_client
    from app.models import Group, group_members
    group = db.query(Group).filter_by(owner_id=user.id).one()
    member = make_user('member@example.com')
    db.execute(group_members.insert().values(user_id=member.id, group_id=group.id)); db.commit()
    assert client.delete('/internal/users/'+OWNER_SUBJECT).status_code == 401
    response = client.delete('/internal/users/'+OWNER_SUBJECT,
        headers={'Authorization':'Bearer '+callback_token()})
    assert response.status_code == 409


def test_account_journey_requires_csrf(password_client):
    client, _, _, _ = password_client
    login(client)
    response = client.post('/auth/account/deletion', data={'confirmation':'EXCLUIR'})
    assert response.status_code == 403


def test_request_status_and_cancel_use_remote_state(password_client):
    client, provider, _, _ = password_client
    login(client)
    page = client.get('/auth/account/deletion')
    assert page.status_code == 200
    response = client.post('/auth/account/deletion', data={'_csrf':csrf(page), 'confirmation':'EXCLUIR', 'group_confirmation':group_confirmation(page)})
    assert response.status_code == 200 and 'Aberta' in response.text
    ticket_id = next(iter(provider.tickets))
    response = client.post('/auth/account/deletion/'+ticket_id+'/cancel', data={'_csrf':csrf(response)})
    assert response.status_code == 200 and 'Solicitação cancelada' in response.text
    assert provider.tickets[ticket_id]['status'] == 'closed'


def test_completed_callback_cleans_profile_and_blocks_old_session(password_client, db):
    from app.models import Group
    client, provider, user, _ = password_client
    login(client)
    group = db.query(Group).filter_by(owner_id=user.id).one()
    from app.models import User
    other = User(email='other@example.com', is_active=True)
    db.add(other)
    db.flush()
    group.owner_id = other.id
    db.commit()
    headers = {'Authorization':'Bearer '+callback_token()}
    assert client.delete('/internal/users/'+OWNER_SUBJECT, headers=headers).status_code == 204
    assert client.delete('/internal/users/'+OWNER_SUBJECT, headers=headers).status_code == 204
    response = client.get('/auth/profile')
    assert response.status_code == 401
    assert response.headers['X-Jaci-Account-Deleted'] == '1'
    assert 'Sua conta foi excluída' in response.text
    assert client.get('/auth/profile', follow_redirects=False).status_code == 303


def test_repeated_request_returns_existing_ticket(password_client):
    client, provider, _, _ = password_client
    login(client)
    for _ in range(2):
        page = client.get('/auth/account/deletion')
        assert client.post('/auth/account/deletion', data={'_csrf':csrf(page),'confirmation':'EXCLUIR', 'group_confirmation':group_confirmation(page)}).status_code == 200
    assert len(provider.tickets) == 1


def test_unknown_or_different_subject_is_404(password_client):
    client, _, _, _ = password_client
    response = client.delete('/internal/users/'+str(uuid.uuid4()),
        headers={'Authorization':'Bearer '+callback_token()})
    assert response.status_code == 404


def test_shared_owner_cannot_request_even_by_direct_post(password_client, db, make_user):
    from app.models import Group, group_members
    client, provider, user, _ = password_client
    login(client)
    group = db.query(Group).filter_by(owner_id=user.id).one()
    member = make_user('another@example.com')
    db.execute(group_members.insert().values(user_id=member.id, group_id=group.id)); db.commit()
    page = client.get('/auth/account/deletion')
    assert 'Transfira a propriedade' in page.text
    response = client.post('/auth/account/deletion', data={'_csrf':csrf(page), 'confirmation':'EXCLUIR'})
    assert response.status_code == 409
    assert not provider.tickets


def test_single_group_requires_acknowledgement_before_request(password_client):
    client, provider, _, _ = password_client
    login(client)
    page = client.get('/auth/account/deletion')
    assert 'serão excluídos junto com sua conta' in page.text
    response = client.post('/auth/account/deletion', data={'_csrf':csrf(page), 'confirmation':'EXCLUIR'})
    assert response.status_code == 409 and not provider.tickets
