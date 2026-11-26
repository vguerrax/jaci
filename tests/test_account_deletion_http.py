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
    monkeypatch.setattr(internal_users, "get_settings", lambda: password_environment[0])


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


def test_callback_owner_conflict_and_missing_auth(password_client):
    client, _, user, _ = password_client
    assert client.delete('/internal/users/'+OWNER_SUBJECT).status_code == 401
    response = client.delete('/internal/users/'+OWNER_SUBJECT,
        headers={'Authorization':'Bearer '+callback_token()})
    assert response.status_code == 409


def test_account_journey_requires_csrf(password_client):
    client, _, _, _ = password_client
    login(client)
    response = client.post('/auth/account/deletion', data={'confirmation':'EXCLUIR'})
    assert response.status_code == 403
