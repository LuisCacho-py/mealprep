"""Page Object para el layout privado, dashboard, planes y panel admin."""

from __future__ import annotations

from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import Select

from tests.e2e.pages.base_page import BasePage, Locator


class DashboardPage(BasePage):
    """Encapsula las interacciones del dashboard, creacion/busqueda de planes y roles."""

    PATH = "/dashboard"
    ADMIN_USERS_PATH = "/admin/usuarios"

    # Layout privado
    USER_NAME: Locator = (By.CSS_SELECTOR, ".user-name")
    ROLE_PILL: Locator = (By.CSS_SELECTOR, ".role-pill")
    ADMIN_NAV_LINK: Locator = (By.CSS_SELECTOR, 'a[href="/admin/usuarios"]')
    LOGOUT_BUTTON: Locator = (By.CSS_SELECTOR, "button.logout-btn")

    # Dashboard y tabs
    DASHBOARD_TITLE: Locator = (By.CSS_SELECTOR, "h1.dash-title")
    TAB_RESUMEN: Locator = (By.ID, "tab-resumen")
    TAB_CREAR: Locator = (By.ID, "tab-crear")
    TAB_PLANES: Locator = (By.ID, "tab-planes")
    TAB_COMPRAS: Locator = (By.ID, "tab-compras")

    # PlanBuilderComponent (#tab-crear)
    PLAN_NAME_INPUT: Locator = (By.ID, "plan-name")
    PLAN_DESC_INPUT: Locator = (By.ID, "plan-description")
    INGREDIENT_SELECT: Locator = (By.ID, "ing-select")
    ADD_INGREDIENT_BUTTON: Locator = (By.CSS_SELECTOR, ".add-row button")
    SELECTED_INGREDIENT_ITEMS: Locator = (By.CSS_SELECTOR, "ul.items li.item")
    SAVE_PLAN_BUTTON: Locator = (By.CSS_SELECTOR, 'button.builder__submit[type="submit"]')

    # PlanListComponent (#tab-planes)
    SEARCH_INPUT: Locator = (By.CSS_SELECTOR, "input.search-input")
    CLEAR_SEARCH_BUTTON: Locator = (By.CSS_SELECTOR, "button.clear-search-btn")
    PLAN_CARDS: Locator = (By.CSS_SELECTOR, "li.plan")
    PLAN_NAME_LINKS: Locator = (By.CSS_SELECTOR, "a.plan__name-link")

    # Vistas Admin y 403
    ADMIN_PAGE_TITLE: Locator = (By.CSS_SELECTOR, "h1.page-title")
    ADMIN_USERS_TABLE: Locator = (By.CSS_SELECTOR, "table.users-table")
    ADMIN_USER_ROWS: Locator = (By.CSS_SELECTOR, "table.users-table tbody tr.table-row")
    FORBIDDEN_TITLE: Locator = (By.CSS_SELECTOR, "h1.forbidden-card__title")

    TAB_MAP: dict[str, Locator] = {
        "resumen": TAB_RESUMEN,
        "crear": TAB_CREAR,
        "planes": TAB_PLANES,
        "compras": TAB_COMPRAS,
    }

    def wait_loaded(self) -> None:
        """Espera a que la ruta del dashboard y su titulo principal sean visibles."""
        self.wait_url_contains(self.PATH)
        self.wait_visible(self.DASHBOARD_TITLE)

    def get_greeting_text(self) -> str:
        """Devuelve el saludo principal visible en el dashboard."""
        return self.wait_visible(self.DASHBOARD_TITLE).text.strip()

    def get_user_role_text(self) -> str:
        """Devuelve el texto de la insignia de rol en la barra superior."""
        return self.wait_visible(self.ROLE_PILL).text.strip()

    def _reliable_click(self, locator: Locator) -> None:
        """Espera a que el elemento sea clickeable y ejecuta el clic sin bloqueo de transiciones."""
        element = self.wait_clickable(locator)
        self.driver.execute_script("arguments[0].click()", element)

    def _reliable_type(self, locator: Locator, value: str) -> None:
        """Escribe texto asegurando que el control reactivo de Angular reciba el valor."""
        element = self.wait_visible(locator)
        element.clear()
        element.send_keys(value)
        if (element.get_attribute("value") or "") != value:
            self.driver.execute_script(
                "arguments[0].value = arguments[1];"
                "arguments[0].dispatchEvent(new Event('input', { bubbles: true }));"
                "arguments[0].dispatchEvent(new Event('change', { bubbles: true }));",
                element,
                value,
            )

    def open_tab(self, tab_key: str) -> None:
        """Cambia a la pestana indicada (resumen, crear, planes o compras)."""
        locator = self.TAB_MAP[tab_key.strip().lower()]
        self._reliable_click(locator)
        self.wait.until(
            lambda drv: drv.find_element(*locator).get_attribute("aria-selected") == "true"
        )

    def is_tab_active(self, tab_key: str) -> bool:
        """Indica si la pestana dada esta seleccionada actualmente."""
        locator = self.TAB_MAP[tab_key.strip().lower()]
        element = self.wait_visible(locator)
        return element.get_attribute("aria-selected") == "true"

    def create_plan(self, name: str, description: str, ingredient_value: str) -> None:
        """Crea un plan completo desde la pestana de creacion."""
        self.open_tab("crear")
        self._reliable_type(self.PLAN_NAME_INPUT, name)
        self._reliable_type(self.PLAN_DESC_INPUT, description)

        select_el = self.wait_visible(self.INGREDIENT_SELECT)
        Select(select_el).select_by_value(ingredient_value)
        self._reliable_click(self.ADD_INGREDIENT_BUTTON)
        self.wait_visible(self.SELECTED_INGREDIENT_ITEMS)

        self._reliable_click(self.SAVE_PLAN_BUTTON)
        self.wait.until(
            lambda drv: (
                drv.find_element(*self.TAB_PLANES).get_attribute("aria-selected") == "true"
            )
        )

    def search_plans(self, query: str) -> None:
        """Escribe un termino en el buscador de planes y espera al filtrado reactivo."""
        self.open_tab("planes")
        self._reliable_type(self.SEARCH_INPUT, query)

    def wait_for_plan_in_list(self, plan_name: str) -> bool:
        """Espera hasta que un plan con el nombre indicado aparezca en las tarjetas."""
        target = plan_name.lower()

        def _has_matching_plan(driver) -> bool:
            links = driver.find_elements(*self.PLAN_NAME_LINKS)
            return any(target in link.text.strip().lower() for link in links)

        return bool(self.wait.until(_has_matching_plan))

    def open_plan_detail(self, plan_name: str) -> None:
        """Hace clic en el enlace de un plan listado para abrir su vista de detalle."""
        self.wait_for_plan_in_list(plan_name)
        target = plan_name.lower()
        for link in self.driver.find_elements(*self.PLAN_NAME_LINKS):
            if target in link.text.strip().lower():
                self.driver.execute_script("arguments[0].click()", link)
                break
        self.wait_url_contains("/dashboard/planes/")

    def is_admin_link_visible(self) -> bool:
        """Verifica si el enlace de administracion es visible en la barra privada."""
        links = self.driver.find_elements(*self.ADMIN_NAV_LINK)
        return any(link.is_displayed() for link in links)

    def open_admin_users_via_nav(self) -> None:
        """Hace clic en el enlace Admin de la barra superior y espera la tabla."""
        self._reliable_click(self.ADMIN_NAV_LINK)
        self.wait_url_contains(self.ADMIN_USERS_PATH)
        self.wait_visible(self.ADMIN_PAGE_TITLE)

    def wait_admin_users_loaded(self) -> int:
        """Espera a que la tabla de usuarios admin cargue filas y devuelve el total."""
        self.wait_visible(self.ADMIN_USERS_TABLE)
        self.wait.until(EC.presence_of_element_located(self.ADMIN_USER_ROWS))
        return len(self.driver.find_elements(*self.ADMIN_USER_ROWS))

    def get_admin_page_title(self) -> str:
        """Devuelve el titulo de la pagina de gestion de usuarios."""
        return self.wait_visible(self.ADMIN_PAGE_TITLE).text.strip()

    def get_forbidden_title(self) -> str:
        """Devuelve el titulo de la pagina 403 Acceso denegado."""
        return self.wait_visible(self.FORBIDDEN_TITLE).text.strip()

    def logout(self) -> None:
        """Cierra la sesion del usuario y espera a que el token local sea eliminado."""
        self._reliable_click(self.LOGOUT_BUTTON)
        self.wait.until(
            lambda drv: drv.execute_script("return window.localStorage.length") == 0
        )

    def has_active_session_storage(self) -> bool:
        """Indica si existen credenciales de sesion almacenadas en localStorage."""
        return bool(self.driver.execute_script("return window.localStorage.length > 0"))
