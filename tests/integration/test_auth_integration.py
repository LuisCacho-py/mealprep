"""Pruebas de integracion de registro, inicio de sesion y perfil autenticado.

Cada caso golpea la API real (`api/auth.cjs`). Los correos se generan al vuelo para
que una corrida no dependa de otra: la API no expone borrado de usuarios, asi que
reutilizar un correo fijo haria fallar la segunda ejecucion con un 409.
"""

from __future__ import annotations

from typing import Any, Callable, Dict

import pytest
import requests

TIMEOUT = 10
PASSWORD_VALIDA = "Integracion123"


@pytest.mark.integration
def test_register_returns_201_with_token_and_public_user(
    api_url: str,
    correo_unico: Callable[..., str],
) -> None:
    """POST /auth/register responde 201 con JWT y el usuario sin passwordHash."""
    correo = correo_unico("registro")

    respuesta = requests.post(
        f"{api_url}/auth/register",
        json={"name": "Ana Integracion", "email": correo, "password": PASSWORD_VALIDA},
        timeout=TIMEOUT,
    )

    assert respuesta.status_code == 201
    cuerpo = respuesta.json()
    assert isinstance(cuerpo["token"], str) and cuerpo["token"]
    usuario = cuerpo["user"]
    assert usuario["email"] == correo
    assert usuario["name"] == "Ana Integracion"
    assert usuario["role"] == "user"
    assert usuario["avatarInitials"] == "AI"
    assert "passwordHash" not in usuario


@pytest.mark.integration
def test_register_normalises_email_to_lowercase_and_trimmed(
    api_url: str,
    correo_unico: Callable[..., str],
) -> None:
    """El correo se guarda en minusculas y sin espacios alrededor."""
    correo = correo_unico("normaliza")

    respuesta = requests.post(
        f"{api_url}/auth/register",
        json={
            "name": "Bruno Normalizado",
            "email": f"  {correo.upper()}  ",
            "password": PASSWORD_VALIDA,
        },
        timeout=TIMEOUT,
    )

    assert respuesta.status_code == 201
    assert respuesta.json()["user"]["email"] == correo


@pytest.mark.integration
@pytest.mark.parametrize(
    "campo,nombre,password",
    [
        ("name", "A", PASSWORD_VALIDA),
        ("name", "N" * 61, PASSWORD_VALIDA),
        ("password", "Nombre Valido", "corta1"),
        ("password", "Nombre Valido", "sololetrasaqui"),
        ("password", "Nombre Valido", "12345678"),
    ],
)
def test_register_rejects_invalid_fields_with_400(
    api_url: str,
    correo_unico: Callable[..., str],
    campo: str,
    nombre: str,
    password: str,
) -> None:
    """Nombre fuera de rango o contrasena debil devuelven 400 con el campo senalado."""
    respuesta = requests.post(
        f"{api_url}/auth/register",
        json={"name": nombre, "email": correo_unico("invalido"), "password": password},
        timeout=TIMEOUT,
    )

    assert respuesta.status_code == 400
    cuerpo = respuesta.json()
    assert cuerpo["message"] == "Revisa los datos del formulario."
    assert campo in cuerpo["errors"]


@pytest.mark.integration
@pytest.mark.parametrize(
    "correo_malo", ["sin-arroba", "sin@dominio", "espacio @x.com", ""]
)
def test_register_rejects_invalid_email_with_400(
    api_url: str, correo_malo: str
) -> None:
    """Un correo que no cumple el formato devuelve 400 con el error en `email`."""
    respuesta = requests.post(
        f"{api_url}/auth/register",
        json={"name": "Correo Malo", "email": correo_malo, "password": PASSWORD_VALIDA},
        timeout=TIMEOUT,
    )

    assert respuesta.status_code == 400
    assert "email" in respuesta.json()["errors"]


@pytest.mark.integration
def test_register_duplicate_email_returns_409(
    api_url: str,
    correo_unico: Callable[..., str],
) -> None:
    """El segundo registro con el mismo correo responde 409 y no crea otra cuenta."""
    correo = correo_unico("duplicado")
    datos = {"name": "Primera Cuenta", "email": correo, "password": PASSWORD_VALIDA}

    primera = requests.post(f"{api_url}/auth/register", json=datos, timeout=TIMEOUT)
    segunda = requests.post(
        f"{api_url}/auth/register",
        json={**datos, "name": "Segunda Cuenta"},
        timeout=TIMEOUT,
    )

    assert primera.status_code == 201
    assert segunda.status_code == 409
    assert segunda.json()["message"] == "Ya existe una cuenta con ese correo."


@pytest.mark.integration
def test_register_ignores_role_sent_by_the_client(
    api_url: str,
    correo_unico: Callable[..., str],
) -> None:
    """El rol lo fija el servidor: pedir `admin` no escala privilegios."""
    respuesta = requests.post(
        f"{api_url}/auth/register",
        json={
            "name": "Intento Admin",
            "email": correo_unico("rol"),
            "password": PASSWORD_VALIDA,
            "role": "admin",
        },
        timeout=TIMEOUT,
    )

    assert respuesta.status_code == 201
    assert respuesta.json()["user"]["role"] == "user"


@pytest.mark.integration
def test_registered_user_can_login_and_read_own_profile(
    api_url: str,
    correo_unico: Callable[..., str],
) -> None:
    """Flujo completo: registro, login con las mismas credenciales y GET /auth/me."""
    correo = correo_unico("flujo")
    registro = requests.post(
        f"{api_url}/auth/register",
        json={"name": "Clara Flujo", "email": correo, "password": PASSWORD_VALIDA},
        timeout=TIMEOUT,
    )
    assert registro.status_code == 201

    login = requests.post(
        f"{api_url}/auth/login",
        json={"email": correo, "password": PASSWORD_VALIDA},
        timeout=TIMEOUT,
    )
    assert login.status_code == 200

    perfil = requests.get(
        f"{api_url}/auth/me",
        headers={"Authorization": f"Bearer {login.json()['token']}"},
        timeout=TIMEOUT,
    )

    assert perfil.status_code == 200
    assert perfil.json()["email"] == correo
    assert perfil.json()["id"] == registro.json()["user"]["id"]
    assert "passwordHash" not in perfil.json()


@pytest.mark.integration
@pytest.mark.parametrize(
    "correo,password",
    [
        ("nadie-no-existe@deficcitto.test", PASSWORD_VALIDA),
        ("carlos@deficcitto.com", "ContrasenaEquivocada9"),
    ],
)
def test_login_with_bad_credentials_returns_401(
    api_url: str,
    correo: str,
    password: str,
) -> None:
    """Correo inexistente o contrasena incorrecta dan el mismo 401 generico."""
    respuesta = requests.post(
        f"{api_url}/auth/login",
        json={"email": correo, "password": password},
        timeout=TIMEOUT,
    )

    assert respuesta.status_code == 401
    assert respuesta.json()["message"] == "Correo o contraseña incorrectos."


@pytest.mark.integration
@pytest.mark.parametrize(
    "cuerpo,campo",
    [
        ({"email": "carlos@deficcitto.com"}, "password"),
        ({"password": "Carlos1234"}, "email"),
        ({}, "email"),
    ],
)
def test_login_without_both_fields_returns_400(
    api_url: str,
    cuerpo: Dict[str, Any],
    campo: str,
) -> None:
    """Si falta el correo o la contrasena la API responde 400 y no 401."""
    respuesta = requests.post(f"{api_url}/auth/login", json=cuerpo, timeout=TIMEOUT)

    assert respuesta.status_code == 400
    assert campo in respuesta.json()["errors"]


@pytest.mark.integration
@pytest.mark.parametrize(
    "cabeceras",
    [
        {},
        {"Authorization": "Bearer token-invalido"},
        {"Authorization": "Bearer "},
        {"Authorization": "token-sin-esquema"},
    ],
    ids=["sin_cabecera", "token_invalido", "token_vacio", "sin_esquema_bearer"],
)
def test_auth_me_without_valid_token_returns_401(
    api_url: str,
    cabeceras: Dict[str, str],
) -> None:
    """GET /auth/me exige un Bearer valido; cualquier otra cosa es 401."""
    respuesta = requests.get(f"{api_url}/auth/me", headers=cabeceras, timeout=TIMEOUT)

    assert respuesta.status_code == 401
    assert "message" in respuesta.json()
