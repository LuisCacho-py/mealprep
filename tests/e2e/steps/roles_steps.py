"""Step definitions para control de acceso basado en roles y panel administrativo."""

from __future__ import annotations

from typing import Any

from behave import then, when


@then("el enlace de administracion no debe ser visible")
def step_verify_admin_link_hidden(context: Any) -> None:
    """Comprueba que un usuario estandar no visualice el enlace Admin."""
    assert not context.dashboard_page.is_admin_link_visible(), (
        "El enlace de administracion no deberia ser visible para un usuario estandar."
    )


@then("el enlace de administracion debe ser visible")
def step_verify_admin_link_visible(context: Any) -> None:
    """Comprueba que un administrador visualice el enlace Admin en el menu."""
    assert context.dashboard_page.is_admin_link_visible(), (
        "El enlace de administracion deberia ser visible para el rol admin."
    )


@when("accedo al panel de gestion de usuarios desde la barra superior")
def step_open_admin_users_panel(context: Any) -> None:
    """Hace clic en el enlace Admin del layout privado."""
    context.dashboard_page.open_admin_users_via_nav()


@then('la pagina de acceso denegado debe mostrar "{expected_text}"')
def step_verify_forbidden_page(context: Any, expected_text: str) -> None:
    """Verifica el encabezado de la vista /403."""
    actual_text = context.dashboard_page.get_forbidden_title()
    assert expected_text in actual_text, (
        f"Se esperaba '{expected_text}' en la vista 403, se obtuvo '{actual_text}'"
    )


@then('el titulo del panel administrativo debe ser "{expected_title}"')
def step_verify_admin_panel_title(context: Any, expected_title: str) -> None:
    """Verifica el titulo principal de la vista /admin/usuarios."""
    actual_title = context.dashboard_page.get_admin_page_title()
    assert expected_title in actual_title, (
        f"Se esperaba '{expected_title}', se obtuvo '{actual_title}'"
    )


@then("la tabla de usuarios debe mostrar al menos {min_rows:d} registros")
def step_verify_admin_users_count(context: Any, min_rows: int) -> None:
    """Comprueba que la tabla de usuarios administrativa cargue los registros esperados."""
    count = context.dashboard_page.wait_admin_users_loaded()
    assert count >= min_rows, (
        f"Se esperaban al menos {min_rows} usuarios en la tabla, se encontraron {count}."
    )
