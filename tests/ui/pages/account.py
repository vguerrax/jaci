from playwright.sync_api import expect
from tests.ui.pages.shopping import BasePage


class AccountDeletionPage(BasePage):
    def request_deletion(self):
        self.goto_path('/auth/profile')
        self.page.get_by_role('link', name='Gerenciar exclusão da conta').click()
        self.page.get_by_label('Estou ciente de que os grupos listados serão excluídos junto com minha conta.').check()
        self.page.get_by_label('Digite EXCLUIR para solicitar a exclusão da conta').fill('EXCLUIR')
        self.page.get_by_role('button', name='Solicitar exclusão', exact=True).click()
        expect(self.page.get_by_text('Estado: Aberta', exact=True)).to_be_visible()

    def cancel_deletion(self):
        self.page.get_by_role('button', name='Cancelar solicitação').click()
        expect(self.page.get_by_text('Solicitação cancelada.', exact=True)).to_be_visible()
