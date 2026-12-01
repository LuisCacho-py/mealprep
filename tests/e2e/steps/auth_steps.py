"""Step definitions para autenticacion y registro en Deficcitto."""

from __future__ import annotations

import uuid
from typing import Any

from behave import given, then, when

from tests.e2e.pages.dashboard_page import DashboardPage
from tests.e2e.pages.login_page import LoginPage
from tests.e2e.pages.register_page import RegisterPage


def _normalize_input(raw_value: str) -> str:
    """Convierte el marcador VACIO en cadena vacia para escenarios de validacion."""
    return "" if raw_value.strip().upper() == "VACIO" else raw_value


@given("que estoy en la pagina de inicio de sesion")
def step_open_login_page(context: Any) -> None:
    """Abre la vista /auth/login usando LoginPage."""
    context.login_page = LoginPage(context.driver, context.base_url)
    context.page = context.login_page
    context.login_page.open()


@given("que estoy en la pagina de registro")
def step_open_register_page(context: Any) -> None:
    """Abre la vista /auth/register usando RegisterPage."""
    context.register_page = RegisterPage(context.driver, context.base_url)
    context.page = context.register_page
    context.register_page.open()


@given('que inicie sesion como "{email}" con contrasena "{password}"')
def step_logged_in_user(context: Any, email: str, password: str) -> None:
    """Autentica al usuario indicado y espera a que el dashboard cargue."""
    context.login_page = LoginPage(context.driver, context.base_url)
    context.login_page.open()
    context.login_page.login_as(email, password)

    context.dashboard_page = DashboardPage(context.driver, context.base_url)
    context.page = context.dashboard_page
    context.dashboard_page.wait_loaded()


@when('inicio sesion con correo "{email}" y contrasena "{password}"')
def step_login_with_credentials(context: Any, email: str, password: str) -> None:
    """Envia credenciales en la pantalla de login."""
    context.login_page.login_as(email, password)
    context.dashboard_page = DashboardPage(context.driver, context.base_url)


@when('envio el formulario de login con correo "{email}" y contrasena "{password}"')
def step_submit_login_validation(context: Any, email: str, password: str) -> None:
    """Completa el formulario de login permitiendo valores vacios o invalidos."""
    context.login_page.login_as(_normalize_input(email), _normalize_input(password))


@when("hago clic en el enlace para registrarme")
def step_click_register_link(context: Any) -> None:
    """Navega desde login al formulario de registro."""
    context.login_page.go_to_register()
    context.register_page = RegisterPage(context.driver, context.base_url)
    context.page = context.register_page


@when(
    'registro un usuario nuevo llamado "{name}" con objetivo "{objective}" '
    'y contrasena "{password}"'
)
def step_register_unique_user(
    context: Any,
    name: str,
    objective: str,
    password: str,
) -> None:
    """Registra un usuario nuevo generando un correo unico por ejecucion."""
    unique_suffix = uuid.uuid4().hex[:8]
    unique_email = f"jorge.e2e.{unique_suffix}@deficcitto.com"
    context.registered_email = unique_email

    context.register_page.fill_registration_form(
        name=name,
        email=unique_email,
        password=password,
        confirm_password=password,
        objective=objective,
        accept_terms=True,
    )
    context.register_page.submit()
    context.dashboard_page = DashboardPage(context.driver, context.base_url)
    context.page = context.dashboard_page


@when(
    'completo el registro para "{name}" con contrasena "{password}" '
    'y confirmacion "{confirm_password}"'
)
def step_register_mismatched_passwords(
    context: Any,
    name: str,
    password: str,
    confirm_password: str,
) -> None:
    """Intenta registrar un usuario con contrasenas distintas."""
    unique_email = f"mismatch.{uuid.uuid4().hex[:8]}@deficcitto.com"
    context.register_page.fill_registration_form(
        name=name,
        email=unique_email,
        password=password,
        confirm_password=confirm_password,
        objective="maintenance",
        accept_terms=True,
    )
    context.register_page.submit()


@when("cierro sesion desde la barra superior")
def step_logout_user(context: Any) -> None:
    """Cierra la sesion del usuario autenticado."""
    context.dashboard_page.logout()


@when('intento abrir directamente la ruta "{path}"')
def step_navigate_directly(context: Any, path: str) -> None:
    """Navega directamente a una ruta para validar guards de autenticacion o rol."""
    context.page.open_path(path)


@then('el saludo del dashboard debe contener "{expected_name}"')
def step_verify_dashboard_greeting(context: Any, expected_name: str) -> None:
    """Verifica que el saludo del dashboard contenga el nombre del usuario."""
    greeting = context.dashboard_page.get_greeting_text()
    assert expected_name in greeting, (
        f"Se esperaba '{expected_name}' en el saludo, se obtuvo '{greeting}'"
    )


@then('la insignia de rol debe mostrar "{expected_role}"')
def step_verify_role_pill(context: Any, expected_role: str) -> None:
    """Verifica el texto de la insignia de rol en el layout privado."""
    role_text = context.dashboard_page.get_user_role_text()
    assert expected_role.lower() in role_text.lower(), (
        f"Se esperaba el rol '{expected_role}', se obtuvo '{role_text}'"
    )


@then('debo ver el error de autenticacion "{expected_error}"')
def step_verify_login_api_error(context: Any, expected_error: str) -> None:
    """Verifica el mensaje de error devuelto por la API en el login."""
    actual_error = context.login_page.get_api_error_text()
    assert expected_error in actual_error, (
        f"Se esperaba el error '{expected_error}', se obtuvo '{actual_error}'"
    )


@then('debo ver el mensaje de validacion de login "{expected_message}"')
def step_verify_login_validation_error(context: Any, expected_message: str) -> None:
    """Verifica el mensaje de validacion en linea del formulario de login."""
    actual_message = context.login_page.get_validation_error_text()
    assert expected_message in actual_message, (
        f"Se esperaba '{expected_message}', se obtuvo '{actual_message}'"
    )


@then('debo ver el error de registro "{expected_error}"')
def step_verify_register_error(context: Any, expected_error: str) -> None:
    """Verifica que el mensaje esperado aparezca entre los errores del registro."""
    errors = context.register_page.get_form_errors_texts()
    assert any(expected_error in err for err in errors), (
        f"No se encontro '{expected_error}' en los errores visibles: {errors}"
    )


@then("la sesion local del navegador debe quedar cerrada")
def step_verify_session_closed(context: Any) -> None:
    """Verifica que el cierre de sesion haya limpiado las credenciales en localStorage."""
    assert not context.dashboard_page.has_active_session_storage(), (
        "Se esperaba localStorage vacio tras cerrar sesion, pero aun hay datos almacenados."
    )
