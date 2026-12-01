"""Page Object para la vista de detalle de plan (/dashboard/planes/:id)."""

from __future__ import annotations

from selenium.webdriver.common.by import By

from tests.e2e.pages.base_page import BasePage, Locator


class PlanDetailPage(BasePage):
    """Encapsula los elementos principales de la vista de detalle de un plan."""

    TITLE: Locator = (By.CSS_SELECTOR, "h1.plan-header-card__title")
    DESCRIPTION: Locator = (By.CSS_SELECTOR, "p.plan-header-card__desc")
    INGREDIENTS_TABLE: Locator = (By.CSS_SELECTOR, "table.ingredients-table")
    ATTACHMENTS_SECTION: Locator = (By.CSS_SELECTOR, '[data-testid="attachments-section"]')
    BACK_TO_DASHBOARD_LINK: Locator = (By.CSS_SELECTOR, "a.back-btn")

    def wait_loaded(self) -> None:
        """Espera a que cargue la URL y el titulo principal del detalle."""
        self.wait_url_contains("/dashboard/planes/")
        self.wait_visible(self.TITLE)

    def get_plan_title(self) -> str:
        """Devuelve el nombre del plan mostrado en el encabezado del detalle."""
        return self.wait_visible(self.TITLE).text.strip()

    def is_ingredients_table_visible(self) -> bool:
        """Indica si la tabla de ingredientes y macronutrientes esta visible."""
        return self.wait_visible(self.INGREDIENTS_TABLE).is_displayed()

    def is_attachments_section_visible(self) -> bool:
        """Indica si la seccion de archivos adjuntos del plan esta visible."""
        return self.wait_visible(self.ATTACHMENTS_SECTION).is_displayed()

    def go_back_to_dashboard(self) -> None:
        """Regresa al dashboard utilizando el boton de la barra superior."""
        self.click(self.BACK_TO_DASHBOARD_LINK)
        self.wait_url_contains("/dashboard")
