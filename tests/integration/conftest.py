"""Fixtures compartidos para las pruebas de integracion contra la API REST."""

from __future__ import annotations

import os
import uuid
from typing import Any, Callable, Dict, Iterator

import pytest
import requests

from .ws_client import RealtimeListener

DEFAULT_API_URL = "http://localhost:3000"
REQUEST_TIMEOUT = 10

# Archivos minimos con la firma magica correcta (ver SIGNATURES en api/files.cjs).
PNG_BYTES = b"\x89PNG\r\n\x1a\n" + b"\x00" * 40
PDF_BYTES = b"%PDF-1.4\n% archivo de prueba\n" + b"\x00" * 24


@pytest.fixture(scope="session")
def api_url() -> str:
    """URL base de la API Express + json-server."""
    return os.getenv("API_BASE_URL", DEFAULT_API_URL).rstrip("/")


@pytest.fixture(scope="session")
def login_as(api_url: str) -> Callable[[str, str], Dict[str, object]]:
    """Inicia sesion contra POST /auth/login y devuelve el JSON {token, user}."""

    def _login(email: str, password: str) -> Dict[str, object]:
        response = requests.post(
            f"{api_url}/auth/login",
            json={"email": email, "password": password},
            timeout=REQUEST_TIMEOUT,
        )
        assert response.status_code == 200, (
            f"Fallo login para {email}: {response.status_code} {response.text}"
        )
        return response.json()

    return _login


@pytest.fixture(scope="session")
def user_headers(login_as: Callable[[str, str], Dict[str, object]]) -> Dict[str, str]:
    """Cabeceras Authorization de usuario estandar (carlos@deficcitto.com)."""
    data = login_as("carlos@deficcitto.com", "Carlos1234")
    return {"Authorization": f"Bearer {data['token']}"}


@pytest.fixture(scope="session")
def admin_headers(login_as: Callable[[str, str], Dict[str, object]]) -> Dict[str, str]:
    """Cabeceras Authorization de administrador (admin@deficcitto.com)."""
    data = login_as("admin@deficcitto.com", "Admin1234")
    return {"Authorization": f"Bearer {data['token']}"}


# ---------------------------------------------------------------------------
# Fixtures de la suite completa de integracion (planes, adjuntos y tiempo real)
# ---------------------------------------------------------------------------


@pytest.fixture(scope="session")
def ws_url(api_url: str) -> str:
    """URL del canal WebSocket, derivada de la URL de la API (comparten puerto)."""
    if api_url.startswith("https://"):
        return f"wss://{api_url[len('https://'):]}"
    return f"ws://{api_url[len('http://'):]}"


@pytest.fixture(scope="session")
def user_account(login_as: Callable[[str, str], Dict[str, Any]]) -> Dict[str, Any]:
    """Sesion completa {token, user} del usuario estandar."""
    return login_as("carlos@deficcitto.com", "Carlos1234")


@pytest.fixture(scope="session")
def admin_account(login_as: Callable[[str, str], Dict[str, Any]]) -> Dict[str, Any]:
    """Sesion completa {token, user} del administrador."""
    return login_as("admin@deficcitto.com", "Admin1234")


@pytest.fixture(scope="session")
def user_token(user_account: Dict[str, Any]) -> str:
    """JWT del usuario estandar: lo necesita el canal WebSocket en la URL."""
    return str(user_account["token"])


@pytest.fixture(scope="session")
def admin_token(admin_account: Dict[str, Any]) -> str:
    """JWT del administrador."""
    return str(admin_account["token"])


@pytest.fixture(scope="session")
def user_id(user_account: Dict[str, Any]) -> str:
    """Id real del usuario estandar.

    Se lee de la propia API en lugar de escribirlo a mano: PROJECT_SPEC.md documenta
    el admin como `usr-001` cuando el seed trae `usr-admin-1`.
    """
    return str(user_account["user"]["id"])


@pytest.fixture(scope="session")
def admin_id(admin_account: Dict[str, Any]) -> str:
    """Id real del administrador, leido de la API."""
    return str(admin_account["user"]["id"])


@pytest.fixture
def crear_plan(
    api_url: str,
    admin_headers: Dict[str, str],
) -> Iterator[Callable[..., Dict[str, Any]]]:
    """Crea planes para una prueba y los borra al terminar.

    La limpieza va con credenciales de administrador, que puede borrar cualquier
    plan, para que ninguna prueba deje registros en la base.
    """
    creados = []

    def _crear(headers: Dict[str, str], **campos: Any) -> Dict[str, Any]:
        cuerpo: Dict[str, Any] = {
            "name": "Plan de integracion",
            "description": "Creado por la suite de pruebas de integracion.",
        }
        cuerpo.update(campos)
        respuesta = requests.post(
            f"{api_url}/plans",
            headers=headers,
            json=cuerpo,
            timeout=REQUEST_TIMEOUT,
        )
        assert respuesta.status_code == 201, respuesta.text
        plan = respuesta.json()
        creados.append(plan["id"])
        return plan

    yield _crear

    for plan_id in creados:
        requests.delete(
            f"{api_url}/plans/{plan_id}",
            headers=admin_headers,
            timeout=REQUEST_TIMEOUT,
        )


@pytest.fixture
def correo_unico() -> Callable[..., str]:
    """Genera correos que no choquen entre pruebas ni entre corridas."""

    def _correo(prefijo: str = "qa") -> str:
        return f"{prefijo}-{uuid.uuid4().hex[:12]}@deficcitto.test"

    return _correo


@pytest.fixture(scope="session")
def png_valido() -> bytes:
    """PNG minimo con la firma magica correcta."""
    return PNG_BYTES


@pytest.fixture(scope="session")
def pdf_valido() -> bytes:
    """PDF minimo con la cabecera %PDF- correcta."""
    return PDF_BYTES


@pytest.fixture
def escuchar_eventos(ws_url: str) -> Iterator[Callable[[str], RealtimeListener]]:
    """Abre canales WebSocket para una prueba y los cierra al terminar."""
    abiertos = []

    def _abrir(token: str) -> RealtimeListener:
        oyente = RealtimeListener(f"{ws_url}/?token={token}")
        abiertos.append(oyente)
        return oyente

    yield _abrir

    for oyente in abiertos:
        oyente.close()
