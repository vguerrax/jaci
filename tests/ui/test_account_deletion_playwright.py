import os
import pytest
from playwright.sync_api import expect
from tests.ui.helpers.playwright import PLAYWRIGHT_SKIP_MARK
from tests.ui.fixtures.passwords import password_account
from tests.ui.pages.shopping import LoginPage

pytestmark = [PLAYWRIGHT_SKIP_MARK, pytest.mark.skipif(
    os.environ.get('JACI_UI_PASSWORD_FLOWS') != '1', reason='Requer provedor sintético.')]


def test_account_deletion_request_and_cancel(page, password_account):
    LoginPage(page).login()
    from tests.ui.pages.account import AccountDeletionPage
    flow = AccountDeletionPage(page)
    flow.request_deletion()
    flow.cancel_deletion()
