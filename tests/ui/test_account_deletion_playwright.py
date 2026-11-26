import os
import pytest
from playwright.sync_api import expect
from tests.ui.helpers.playwright import PLAYWRIGHT_SKIP_MARK
from tests.ui.fixtures.passwords import password_account, single_account_group
from tests.ui.pages.shopping import LoginPage

pytestmark = [PLAYWRIGHT_SKIP_MARK, pytest.mark.skipif(
    os.environ.get('JACI_UI_PASSWORD_FLOWS') != '1', reason='Requer provedor sintético.')]


def test_account_deletion_request_and_cancel(page, single_account_group):
    LoginPage(page).login()
    from tests.ui.pages.account import AccountDeletionPage
    flow = AccountDeletionPage(page)
    flow.request_deletion()
    flow.cancel_deletion()


def test_shared_group_owner_is_blocked_before_request(page, password_account):
    LoginPage(page).login()
    page.goto(os.environ['PLAYWRIGHT_BASE_URL']+'/auth/account/deletion')
    expect(page.get_by_text('Transfira a propriedade destes grupos com outros membros antes de solicitar a exclusão da conta.')).to_be_visible()
    expect(page.get_by_role('button', name='Solicitar exclusão', exact=True)).to_be_disabled()
    assert password_account.get('/_tests/outbox').json() == []
