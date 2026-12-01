"""Step definitions para navegacion de pestanas, creacion, busqueda y detalle de planes."""

from __future__ import annotations

import uuid
from typing import Any

from behave import then, when

from tests.e2e.pages.plan_detail_page import PlanDetailPage


@when('selecciono la pestana "{tab_name}" del dashboard')
def step_select_dashboard_tab(context: Any, tab_name: str) -> None:
    """Hace clic en una pestana del dashboard."""
    context.dashboard_page.open_tab(tab_name)


@then('la pestana "{tab_name}" debe estar activa')
def step_verify_dashboard_tab_active(context: Any, tab_name: str) -> None:
    """Comprueba que la pestana indicada este activa."""
    assert context.dashboard_page.is_tab_active(tab_name), (
        f"La pestana '{tab_name}' no se encuentra activa."
    )


@when(
    'creo un plan unico con base "{base_name}", descripcion "{description}" '
    'e ingrediente "{ingredient_id}"'
)
def step_create_unique_plan(
    context: Any,
    base_name: str,
    description: str,
    ingredient_id: str,
) -> None:
    """Crea un plan con nombre unico para evitar colisiones entre ejecuciones."""
    unique_name = f"{base_name} {uuid.uuid4().hex[:6]}"
    context.created_plan_name = unique_name
    context.dashboard_page.create_plan(unique_name, description, ingredient_id)


@when("busco el plan recien creado en la lista de planes")
def step_search_created_plan(context: Any) -> None:
    """Filtra la lista de planes utilizando el nombre del plan recien creado."""
    context.dashboard_page.search_plans(context.created_plan_name)


@when('busco el plan "{plan_name}" en la lista de planes')
def step_search_named_plan(context: Any, plan_name: str) -> None:
    """Filtra la lista de planes con el nombre indicado."""
    context.dashboard_page.search_plans(plan_name)


@then("el plan recien creado debe aparecer en los resultados")
def step_verify_created_plan_listed(context: Any) -> None:
    """Verifica que el plan creado aparezca en la lista filtrada."""
    assert context.dashboard_page.wait_for_plan_in_list(context.created_plan_name), (
        f"El plan '{context.created_plan_name}' no aparecio en la lista de planes."
    )


@then('el plan "{plan_name}" debe aparecer en los resultados')
def step_verify_named_plan_listed(context: Any, plan_name: str) -> None:
    """Verifica que el plan buscado aparezca en la lista de tarjetas."""
    assert context.dashboard_page.wait_for_plan_in_list(plan_name), (
        f"El plan '{plan_name}' no aparecio en los resultados."
    )


@when('abro el detalle del plan "{plan_name}"')
def step_open_plan_detail(context: Any, plan_name: str) -> None:
    """Hace clic en el plan indicado para navegar a su vista de detalle."""
    context.dashboard_page.open_plan_detail(plan_name)
    context.plan_detail_page = PlanDetailPage(context.driver, context.base_url)
    context.page = context.plan_detail_page
    context.plan_detail_page.wait_loaded()


@then('el detalle del plan debe mostrar el titulo "{expected_title}"')
def step_verify_plan_detail_title(context: Any, expected_title: str) -> None:
    """Valida el encabezado principal de la vista de detalle del plan."""
    actual_title = context.plan_detail_page.get_plan_title()
    assert expected_title in actual_title, (
        f"Se esperaba '{expected_title}' en el detalle, se obtuvo '{actual_title}'"
    )


@then("la seccion de archivos adjuntos debe ser visible")
def step_verify_attachments_visible(context: Any) -> None:
    """Valida que la seccion de archivos adjuntos y la tabla de ingredientes sean visibles."""
    assert context.plan_detail_page.is_ingredients_table_visible(), (
        "La tabla de ingredientes no es visible en el detalle del plan."
    )
    assert context.plan_detail_page.is_attachments_section_visible(), (
        "La seccion de archivos adjuntos no es visible en el detalle del plan."
    )
