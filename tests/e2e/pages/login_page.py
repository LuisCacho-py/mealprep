"""Page Object para la vista de inicio de sesion (/auth/login)."""

from __future__ import annotations

from selenium.webdriver.common.by import By

from tests.e2e.pages.base_page import BasePage, Locator


class LoginPage(BasePage):
    """Encapsula los elementos e interacciones de la pantalla de login."""

    PATH = "/auth/login"

    HEADING: Locator = (By.CSS_SELECTOR, "h1.auth-form__title")
    EMAIL_INPUT: Locator = (By.ID, "email")
    PASSWORD_INPUT: Locator = (By.ID, "password")
    EMAIL_ERROR: Locator = (By.ID, "email-error")
    PASSWORD_ERROR: Locator = (By.ID, "pw-error")
    API_ERROR: Locator = (By.CSS_SELECTOR, ".auth-form__api-error")
    SUBMIT_BUTTON: Locator = (By.CSS_SELECTOR, 'button.auth-form__submit[type="submit"]')
    REGISTER_LINK: Locator = (By.CSS_SELECTOR, 'a[href*="/auth/register"], a.auth-form__link')

    def open(self) -> None:
        """Abre la ruta de inicio de sesion y espera a que el formulario cargue."""
        self.open_path(self.PATH)
        self.wait_visible(self.EMAIL_INPUT)

    def get_heading_text(self) -> str:
        """Devuelve el texto del titulo principal del formulario."""
        return self.wait_visible(self.HEADING).text.strip()

    def enter_email(self, email: str) -> None:
        """Ingresa un correo en el campo de email."""
        self.type_text(self.EMAIL_INPUT, email)

    def enter_password(self, password: str) -> None:
        """Ingresa una contrasena en el campo de password."""
        self.type_text(self.PASSWORD_INPUT, password)

    def submit(self) -> None:
        """Envia el formulario de inicio de sesion."""
        self.click(self.SUBMIT_BUTTON)

    def login_as(self, email: str, password: str) -> None:
        """Completa las credenciales y envia el formulario."""
        self.enter_email(email)
        self.enter_password(password)
        self.submit()

    def get_api_error_text(self) -> str:
        """Espera y devuelve el mensaje de error retornado por la API."""
        return self.wait_visible(self.API_ERROR).text.strip()

    def get_validation_error_text(self) -> str:
        """Espera a que aparezca un error de validacion de campo y devuelve su texto."""
        error_locator: Locator = (By.CSS_SELECTOR, "#email-error, #pw-error")
        return self.wait_visible(error_locator).text.strip()

    def go_to_register(self) -> None:
        """Hace clic en el enlace para navegar al formulario de registro."""
        self.click(self.REGISTER_LINK)
        self.wait_url_contains("/auth/register")
