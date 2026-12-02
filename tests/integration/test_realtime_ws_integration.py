"""Pruebas de integracion del canal WebSocket en tiempo real (`api/realtime.cjs`).

El canal comparte puerto con la API y el token viaja en la URL de conexion, porque
un navegador no puede poner el encabezado Authorization en un WebSocket. Cada
prueba provoca una operacion HTTP real sobre /plans y comprueba que el evento
correspondiente llega al canal del dueno.
"""

from __future__ import annotations

from typing import Any, Callable, Dict

import pytest
import requests
from websocket import WebSocketBadStatusException, create_connection

from .ws_client import RealtimeListener

TIMEOUT = 10
CONEXION_TIMEOUT = 5


@pytest.mark.integration
def test_websocket_accepts_a_valid_token(ws_url: str, user_token: str) -> None:
    """Con un JWT valido el canal se abre y queda conectado."""
    conexion = create_connection(
        f"{ws_url}/?token={user_token}",
        timeout=CONEXION_TIMEOUT,
        suppress_origin=True,
    )
    try:
        assert conexion.connected
    finally:
        conexion.close()


@pytest.mark.integration
@pytest.mark.parametrize(
    "ruta,esperado",
    [
        ("/", 401),
        ("/?token=", 401),
        ("/?token=token-invalido", 401),
    ],
    ids=["sin_token", "token_vacio", "token_invalido"],
)
def test_websocket_rejects_connections_without_a_valid_token(
    ws_url: str,
    ruta: str,
    esperado: int,
) -> None:
    """Sin token o con un token invalido el upgrade se rechaza con 401."""
    with pytest.raises(WebSocketBadStatusException) as error:
        create_connection(
            f"{ws_url}{ruta}",
            timeout=CONEXION_TIMEOUT,
            suppress_origin=True,
        )

    assert error.value.status_code == esperado


@pytest.mark.integration
def test_websocket_rejects_an_unknown_path(ws_url: str, user_token: str) -> None:
    """El canal solo escucha en / y /ws; otra ruta responde 404."""
    with pytest.raises(WebSocketBadStatusException) as error:
        create_connection(
            f"{ws_url}/ruta-inexistente?token={user_token}",
            timeout=CONEXION_TIMEOUT,
            suppress_origin=True,
        )

    assert error.value.status_code == 404


@pytest.mark.integration
def test_websocket_rejects_an_origin_outside_cors(ws_url: str, user_token: str) -> None:
    """Un Origin que no esta en CORS_ORIGIN se rechaza con 403 aunque el token sea valido."""
    with pytest.raises(WebSocketBadStatusException) as error:
        create_connection(
            f"{ws_url}/?token={user_token}",
            timeout=CONEXION_TIMEOUT,
            origin="http://sitio-no-permitido.test",
        )

    assert error.value.status_code == 403


@pytest.mark.integration
def test_creating_a_plan_publishes_plan_created(
    user_headers: Dict[str, str],
    user_token: str,
    user_id: str,
    crear_plan: Callable[..., Dict[str, Any]],
    escuchar_eventos: Callable[[str], RealtimeListener],
) -> None:
    """POST /plans publica plan:created con el plan y quien lo provoco."""
    oyente = escuchar_eventos(user_token)

    plan = crear_plan(user_headers, name="Plan que avisa al crearse")

    mensaje = oyente.esperar("plan:created", plan_id=plan["id"])
    assert mensaje is not None, f"no llego plan:created; se vio {oyente.eventos()}"
    assert mensaje["data"]["name"] == "Plan que avisa al crearse"
    assert mensaje["data"]["ownerId"] == user_id
    assert mensaje["actorId"] == user_id
    assert "at" in mensaje


@pytest.mark.integration
@pytest.mark.parametrize("metodo", ["put", "patch"])
def test_editing_a_plan_publishes_plan_updated(
    api_url: str,
    user_headers: Dict[str, str],
    user_token: str,
    crear_plan: Callable[..., Dict[str, Any]],
    escuchar_eventos: Callable[[str], RealtimeListener],
    metodo: str,
) -> None:
    """PUT y PATCH sobre un plan publican plan:updated."""
    plan = crear_plan(user_headers, name="Plan que avisa al cambiar")
    oyente = escuchar_eventos(user_token)

    respuesta = requests.request(
        metodo,
        f"{api_url}/plans/{plan['id']}",
        headers=user_headers,
        json={"name": "Plan que avisa al cambiar v2"},
        timeout=TIMEOUT,
    )
    assert respuesta.status_code == 200

    mensaje = oyente.esperar("plan:updated", plan_id=plan["id"])
    assert mensaje is not None, f"no llego plan:updated; se vio {oyente.eventos()}"
    assert mensaje["data"]["name"] == "Plan que avisa al cambiar v2"


@pytest.mark.integration
def test_deleting_a_plan_publishes_plan_deleted(
    api_url: str,
    user_headers: Dict[str, str],
    user_token: str,
    crear_plan: Callable[..., Dict[str, Any]],
    escuchar_eventos: Callable[[str], RealtimeListener],
) -> None:
    """DELETE /plans/:id publica plan:deleted con el id del plan borrado."""
    plan = crear_plan(user_headers, name="Plan que avisa al borrarse")
    oyente = escuchar_eventos(user_token)

    borrado = requests.delete(
        f"{api_url}/plans/{plan['id']}",
        headers=user_headers,
        timeout=TIMEOUT,
    )
    assert borrado.status_code == 200

    mensaje = oyente.esperar("plan:deleted", plan_id=plan["id"])
    assert mensaje is not None, f"no llego plan:deleted; se vio {oyente.eventos()}"
    assert mensaje["data"] == {"id": str(plan["id"])}


@pytest.mark.integration
def test_uploading_an_attachment_publishes_plan_file_added(
    api_url: str,
    user_headers: Dict[str, str],
    user_token: str,
    crear_plan: Callable[..., Dict[str, Any]],
    escuchar_eventos: Callable[[str], RealtimeListener],
    png_valido: bytes,
) -> None:
    """Subir un adjunto publica plan:file-added con los datos del archivo."""
    plan = crear_plan(user_headers, name="Plan que avisa su adjunto")
    oyente = escuchar_eventos(user_token)

    subida = requests.post(
        f"{api_url}/plans/{plan['id']}/files",
        headers=user_headers,
        files={"file": ("aviso.png", png_valido, "image/png")},
        timeout=TIMEOUT,
    )
    assert subida.status_code == 201

    mensaje = oyente.esperar("plan:file-added", plan_id=subida.json()["id"])
    assert mensaje is not None, f"no llego plan:file-added; se vio {oyente.eventos()}"
    assert mensaje["data"]["planId"] == str(plan["id"])
    assert mensaje["data"]["name"] == "aviso.png"


@pytest.mark.integration
def test_admin_receives_events_of_a_plan_of_another_owner(
    admin_token: str,
    user_headers: Dict[str, str],
    user_id: str,
    crear_plan: Callable[..., Dict[str, Any]],
    escuchar_eventos: Callable[[str], RealtimeListener],
) -> None:
    """La regla de dueno del canal deja pasar al admin los eventos de otros."""
    oyente = escuchar_eventos(admin_token)

    plan = crear_plan(user_headers, name="Plan de Carlos que ve el admin")

    mensaje = oyente.esperar("plan:created", plan_id=plan["id"])
    assert (
        mensaje is not None
    ), f"el admin no vio plan:created; se vio {oyente.eventos()}"
    assert mensaje["data"]["ownerId"] == user_id
    assert mensaje["actorId"] == user_id
