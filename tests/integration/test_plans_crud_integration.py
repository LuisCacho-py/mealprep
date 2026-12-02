"""Pruebas de integracion del CRUD de /plans y de la regla de dueno.

Cubren el ciclo completo de un plan, el filtrado por dueno que aplica
`api/middleware.cjs`, la busqueda y la paginacion de json-server, y los codigos de
error de la coleccion. Cada plan creado se borra en el teardown del fixture
`crear_plan`, asi que la base queda como estaba.
"""

from __future__ import annotations

import uuid
from typing import Any, Callable, Dict

import pytest
import requests

TIMEOUT = 10


@pytest.mark.integration
def test_plan_lifecycle_post_get_put_patch_delete(
    api_url: str,
    user_headers: Dict[str, str],
    crear_plan: Callable[..., Dict[str, Any]],
) -> None:
    """Ciclo completo de un plan: crear, leer, reemplazar, marcar favorito y borrar."""
    plan = crear_plan(
        user_headers, name="Plan ciclo completo", description="Version inicial"
    )
    plan_id = plan["id"]
    assert plan.get("isFavorite") is not True

    leido = requests.get(
        f"{api_url}/plans/{plan_id}", headers=user_headers, timeout=TIMEOUT
    )
    assert leido.status_code == 200
    assert leido.json()["name"] == "Plan ciclo completo"

    reemplazado = requests.put(
        f"{api_url}/plans/{plan_id}",
        headers=user_headers,
        json={"name": "Plan ciclo completo v2", "description": "Version reemplazada"},
        timeout=TIMEOUT,
    )
    assert reemplazado.status_code == 200
    assert reemplazado.json()["name"] == "Plan ciclo completo v2"

    favorito = requests.patch(
        f"{api_url}/plans/{plan_id}",
        headers=user_headers,
        json={"isFavorite": True},
        timeout=TIMEOUT,
    )
    assert favorito.status_code == 200
    assert favorito.json()["isFavorite"] is True
    assert favorito.json()["name"] == "Plan ciclo completo v2"

    borrado = requests.delete(
        f"{api_url}/plans/{plan_id}", headers=user_headers, timeout=TIMEOUT
    )
    assert borrado.status_code == 200

    tras_borrar = requests.get(
        f"{api_url}/plans/{plan_id}", headers=user_headers, timeout=TIMEOUT
    )
    assert tras_borrar.status_code == 404


@pytest.mark.integration
def test_user_listing_only_contains_own_plans(
    api_url: str,
    user_headers: Dict[str, str],
    user_id: str,
) -> None:
    """GET /plans con rol user devuelve unicamente los planes de ese usuario."""
    respuesta = requests.get(f"{api_url}/plans", headers=user_headers, timeout=TIMEOUT)

    assert respuesta.status_code == 200
    planes = respuesta.json()
    assert planes, "el seed debe traer planes para el usuario de prueba"
    assert {plan["ownerId"] for plan in planes} == {user_id}


@pytest.mark.integration
def test_admin_listing_includes_plans_of_other_users(
    api_url: str,
    user_headers: Dict[str, str],
    admin_headers: Dict[str, str],
    crear_plan: Callable[..., Dict[str, Any]],
) -> None:
    """El admin ve los planes de todos; el usuario no ve el plan del admin."""
    plan_del_admin = crear_plan(admin_headers, name="Plan solo del admin")

    como_admin = requests.get(
        f"{api_url}/plans", headers=admin_headers, timeout=TIMEOUT
    )
    como_usuario = requests.get(
        f"{api_url}/plans", headers=user_headers, timeout=TIMEOUT
    )

    ids_admin = {plan["id"] for plan in como_admin.json()}
    ids_usuario = {plan["id"] for plan in como_usuario.json()}
    assert plan_del_admin["id"] in ids_admin
    assert plan_del_admin["id"] not in ids_usuario
    assert ids_usuario.issubset(ids_admin)


@pytest.mark.integration
def test_search_with_q_finds_the_plan_by_name(
    api_url: str,
    user_headers: Dict[str, str],
    crear_plan: Callable[..., Dict[str, Any]],
) -> None:
    """El parametro `q` de json-server encuentra el plan por su nombre."""
    etiqueta = f"zanahoria{uuid.uuid4().hex[:8]}"
    plan = crear_plan(user_headers, name=f"Plan {etiqueta}")

    respuesta = requests.get(
        f"{api_url}/plans",
        headers=user_headers,
        params={"q": etiqueta},
        timeout=TIMEOUT,
    )

    assert respuesta.status_code == 200
    assert [encontrado["id"] for encontrado in respuesta.json()] == [plan["id"]]


@pytest.mark.integration
def test_pagination_reports_total_in_x_total_count_header(
    api_url: str,
    user_headers: Dict[str, str],
) -> None:
    """Con `_page` y `_limit`, X-Total-Count trae el total y las paginas no se repiten."""
    completo = requests.get(f"{api_url}/plans", headers=user_headers, timeout=TIMEOUT)
    total = len(completo.json())
    assert total >= 6, "el seed debe traer suficientes planes para paginar"

    primera = requests.get(
        f"{api_url}/plans",
        headers=user_headers,
        params={"_page": 1, "_limit": 5},
        timeout=TIMEOUT,
    )
    segunda = requests.get(
        f"{api_url}/plans",
        headers=user_headers,
        params={"_page": 2, "_limit": 5},
        timeout=TIMEOUT,
    )

    assert primera.status_code == 200
    assert primera.headers["X-Total-Count"] == str(total)
    assert len(primera.json()) == 5
    assert len(segunda.json()) == min(5, total - 5)

    ids_primera = {plan["id"] for plan in primera.json()}
    ids_segunda = {plan["id"] for plan in segunda.json()}
    assert not ids_primera & ids_segunda


@pytest.mark.integration
@pytest.mark.parametrize("metodo", ["get", "put", "patch", "delete"])
def test_user_cannot_touch_a_plan_of_another_owner(
    api_url: str,
    user_headers: Dict[str, str],
    admin_headers: Dict[str, str],
    crear_plan: Callable[..., Dict[str, Any]],
    metodo: str,
) -> None:
    """Leer o modificar un plan ajeno responde 403 para el rol user."""
    ajeno = crear_plan(admin_headers, name="Plan ajeno")

    respuesta = requests.request(
        metodo,
        f"{api_url}/plans/{ajeno['id']}",
        headers=user_headers,
        json={"name": "intento de cambio"},
        timeout=TIMEOUT,
    )

    assert respuesta.status_code == 403
    assert respuesta.json()["message"] == "Este plan pertenece a otro usuario."


@pytest.mark.integration
def test_admin_can_read_a_plan_of_another_owner(
    api_url: str,
    admin_headers: Dict[str, str],
    user_headers: Dict[str, str],
    crear_plan: Callable[..., Dict[str, Any]],
) -> None:
    """El admin si puede leer el plan de otro usuario."""
    del_usuario = crear_plan(user_headers, name="Plan de Carlos visible al admin")

    respuesta = requests.get(
        f"{api_url}/plans/{del_usuario['id']}",
        headers=admin_headers,
        timeout=TIMEOUT,
    )

    assert respuesta.status_code == 200
    assert respuesta.json()["id"] == del_usuario["id"]


@pytest.mark.integration
def test_client_cannot_forge_owner_id_on_create(
    api_url: str,
    user_headers: Dict[str, str],
    user_id: str,
    admin_id: str,
    crear_plan: Callable[..., Dict[str, Any]],
) -> None:
    """El servidor fija ownerId con el usuario del token, aunque el cliente mande otro."""
    del api_url
    plan = crear_plan(user_headers, name="Plan con dueno falsificado", ownerId=admin_id)

    assert plan["ownerId"] == user_id


@pytest.mark.integration
def test_put_cannot_change_the_owner_of_a_plan(
    api_url: str,
    user_headers: Dict[str, str],
    user_id: str,
    admin_id: str,
    crear_plan: Callable[..., Dict[str, Any]],
) -> None:
    """Un PUT que intenta mover el plan a otro dueno conserva el dueno original."""
    plan = crear_plan(user_headers, name="Plan que no cambia de dueno")

    respuesta = requests.put(
        f"{api_url}/plans/{plan['id']}",
        headers=user_headers,
        json={"name": "Plan que no cambia de dueno", "ownerId": admin_id},
        timeout=TIMEOUT,
    )

    assert respuesta.status_code == 200
    assert respuesta.json()["ownerId"] == user_id


@pytest.mark.integration
def test_patch_ignores_the_owner_id_sent_by_the_client(
    api_url: str,
    user_headers: Dict[str, str],
    user_id: str,
    admin_id: str,
    crear_plan: Callable[..., Dict[str, Any]],
) -> None:
    """Un PATCH con ownerId lo descarta y aplica solo el resto de los campos."""
    plan = crear_plan(user_headers, name="Plan con patch")

    respuesta = requests.patch(
        f"{api_url}/plans/{plan['id']}",
        headers=user_headers,
        json={"isFavorite": True, "ownerId": admin_id},
        timeout=TIMEOUT,
    )

    assert respuesta.status_code == 200
    assert respuesta.json()["isFavorite"] is True
    assert respuesta.json()["ownerId"] == user_id


@pytest.mark.integration
def test_get_unknown_plan_returns_404(
    api_url: str, user_headers: Dict[str, str]
) -> None:
    """Pedir un plan que no existe responde 404."""
    respuesta = requests.get(
        f"{api_url}/plans/plan-que-no-existe",
        headers=user_headers,
        timeout=TIMEOUT,
    )

    assert respuesta.status_code == 404


@pytest.mark.integration
def test_unsupported_method_on_collection_returns_405(
    api_url: str,
    user_headers: Dict[str, str],
) -> None:
    """La coleccion /plans solo acepta GET y POST; lo demas es 405."""
    respuesta = requests.put(
        f"{api_url}/plans", headers=user_headers, json={}, timeout=TIMEOUT
    )

    assert respuesta.status_code == 405
    assert respuesta.json()["message"] == "Método no permitido."


@pytest.mark.integration
def test_unknown_nested_path_under_plans_returns_404(
    api_url: str,
    user_headers: Dict[str, str],
) -> None:
    """Una ruta anidada que no existe bajo /plans responde 404 y no llega a json-server."""
    respuesta = requests.get(
        f"{api_url}/plans/plan-001/subrecurso/raro",
        headers=user_headers,
        timeout=TIMEOUT,
    )

    assert respuesta.status_code == 404
