"""Page Object para la vista de registro (/auth/register)."""

from __future__ import annotations

from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import Select

from tests.e2e.pages.base_page import BasePage, Locator


class RegisterPage(BasePage):
    """Encapsula los elementos e interacciones del formulario de registro."""

    PATH = "/auth/register"

    HEADING: Locator = (By.CSS_SELECTOR, "h1.auth-form__title")
    NAME_INPUT: Locator = (By.ID, "reg-name")
    EMAIL_INPUT: Locator = (By.ID, "reg-email")
    OBJECTIVE_SELECT: Locator = (By.ID, "reg-objective")
    PASSWORD_INPUT: Locator = (By.ID, "reg-password")
    CONFIRM_PASSWORD_INPUT: Locator = (By.ID, "reg-confirm")
    TERMS_CHECKBOX: Locator = (By.CSS_SELECTOR, 'input.auth-form__checkbox[type="checkbox"]')
    SUBMIT_BUTTON: Locator = (By.CSS_SELECTOR, 'button.auth-form__submit[type="submit"]')
    FORM_ERRORS: Locator = (By.CSS_SELECTOR, "p.form-error")
    API_ERROR: Locator = (By.CSS_SELECTOR, ".auth-form__api-error")

    def open(self) -> None:
        """Abre la pantalla de registro y espera a que el formulario sea visible."""
        self.open_path(self.PATH)
        self.wait_visible(self.NAME_INPUT)

    def get_heading_text(self) -> str:
        """Devuelve el texto del encabezado del formulario de registro."""
        return self.wait_visible(self.HEADING).text.strip()

    def fill_registration_form(
        self,
        name: str,
        email: str,
        password: str,
        confirm_password: str,
        objective: str = "maintenance",
        accept_terms: bool = True,
    ) -> None:
        """Rellena todos los campos del formulario de registro."""
        self.type_text(self.NAME_INPUT, name)
        self.type_text(self.EMAIL_INPUT, email)

        select_el = self.wait_visible(self.OBJECTIVE_SELECT)
        Select(select_el).select_by_value(objective)

        self.type_text(self.PASSWORD_INPUT, password)
        self.type_text(self.CONFIRM_PASSWORD_INPUT, confirm_password)

        if accept_terms:
            self.accept_terms()

    def accept_terms(self) -> None:
        """Marca la casilla de aceptacion de terminos si aun no esta seleccionada."""
        checkbox = self.wait_clickable(self.TERMS_CHECKBOX)
        if not checkbox.is_selected():
            checkbox.click()

    def submit(self) -> None:
        """Envia el formulario de registro."""
        button = self.wait_clickable(self.SUBMIT_BUTTON)
        self.driver.execute_script("arguments[0].click()", button)

    def get_form_errors_texts(self) -> list[str]:
        """Espera a que exista al menos un error en el formulario y devuelve sus textos."""
        self.wait_visible(self.FORM_ERRORS)
        elements = self.driver.find_elements(*self.FORM_ERRORS)
        return [el.text.strip() for el in elements if el.text.strip()]
