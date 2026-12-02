"""Pruebas de integracion de los adjuntos de un plan (/plans/:id/files).

`api/files.cjs` no se conforma con el Content-Type que declara el cliente: tambien
comprueba los primeros bytes del archivo contra la firma magica del tipo. Por eso
los archivos de prueba se arman en memoria con la cabecera correcta, y hay un caso
que manda una firma falsa para comprobar que se rechaza.
"""

from __future__ import annotations

from typing import Any, Callable, Dict

import pytest
import requests

TIMEOUT = 10
NO_ENCONTRADO = "No encontramos lo que buscabas."
PLAN_AJENO = "Este plan pertenece a otro usuario."


def subir(
    api_url: str, plan_id: str, headers: Dict[str, str], archivo: Any
) -> requests.Response:
    """Sube un archivo al plan indicado en el campo multipart `file`."""
    return requests.post(
        f"{api_url}/plans/{plan_id}/files",
        headers=headers,
        files={"file": archivo},
        timeout=TIMEOUT,
    )


@pytest.mark.integration
def test_new_plan_has_no_attachments(
    api_url: str,
    user_headers: Dict[str, str],
    crear_plan: Callable[..., Dict[str, Any]],
) -> None:
    """Un plan recien creado lista cero adjuntos y reporta X-Total-Count en 0."""
    plan = crear_plan(user_headers, name="Plan sin adjuntos")

    respuesta = requests.get(
        f"{api_url}/plans/{plan['id']}/files",
        headers=user_headers,
        timeout=TIMEOUT,
    )

    assert respuesta.status_code == 200
    assert respuesta.headers["X-Total-Count"] == "0"
    assert respuesta.json() == []


@pytest.mark.integration
def test_upload_png_returns_201_with_attachment_metadata(
    api_url: str,
    user_headers: Dict[str, str],
    crear_plan: Callable[..., Dict[str, Any]],
    png_valido: bytes,
) -> None:
    """Subir un PNG valido devuelve 201 con los metadatos del adjunto y su URL."""
    plan = crear_plan(user_headers, name="Plan con imagen")

    respuesta = subir(
        api_url,
        plan["id"],
        user_headers,
        ("captura.png", png_valido, "image/png"),
    )

    assert respuesta.status_code == 201
    adjunto = respuesta.json()
    assert adjunto["planId"] == str(plan["id"])
    assert adjunto["name"] == "captura.png"
    assert adjunto["mimeType"] == "image/png"
    assert adjunto["size"] == len(png_valido)
    assert adjunto["url"].endswith(f"/plans/{plan['id']}/files/{adjunto['id']}")
    assert "storedName" not in adjunto


@pytest.mark.integration
def test_upload_pdf_is_accepted(
    api_url: str,
    user_headers: Dict[str, str],
    crear_plan: Callable[..., Dict[str, Any]],
    pdf_valido: bytes,
) -> None:
    """El PDF tambien esta en la lista de tipos permitidos."""
    plan = crear_plan(user_headers, name="Plan con pdf")

    respuesta = subir(
        api_url, plan["id"], user_headers, ("menu.pdf", pdf_valido, "application/pdf")
    )

    assert respuesta.status_code == 201
    assert respuesta.json()["mimeType"] == "application/pdf"


@pytest.mark.integration
def test_upload_of_disallowed_mime_type_returns_415(
    api_url: str,
    user_headers: Dict[str, str],
    crear_plan: Callable[..., Dict[str, Any]],
) -> None:
    """Un tipo que no esta permitido se rechaza con 415 antes de guardarse."""
    plan = crear_plan(user_headers, name="Plan con tipo no permitido")

    respuesta = subir(
        api_url, plan["id"], user_headers, ("notas.txt", b"texto plano", "text/plain")
    )

    assert respuesta.status_code == 415
    assert (
        respuesta.json()["message"]
        == "Tipo de archivo no permitido. Usa JPG, PNG, WebP o PDF."
    )


@pytest.mark.integration
def test_upload_with_fake_signature_returns_415(
    api_url: str,
    user_headers: Dict[str, str],
    crear_plan: Callable[..., Dict[str, Any]],
) -> None:
    """Declarar image/png con un contenido que no es PNG se rechaza con 415."""
    plan = crear_plan(user_headers, name="Plan con firma falsa")

    respuesta = subir(
        api_url,
        plan["id"],
        user_headers,
        ("miente.png", b"esto no es un png de verdad", "image/png"),
    )

    assert respuesta.status_code == 415
    assert (
        respuesta.json()["message"]
        == "El contenido del archivo no coincide con su tipo."
    )

    lista = requests.get(
        f"{api_url}/plans/{plan['id']}/files",
        headers=user_headers,
        timeout=TIMEOUT,
    )
    assert lista.json() == [], "el archivo rechazado no debe quedar registrado"


@pytest.mark.integration
def test_upload_without_file_field_returns_400(
    api_url: str,
    user_headers: Dict[str, str],
    crear_plan: Callable[..., Dict[str, Any]],
) -> None:
    """Un multipart sin el campo `file` responde 400 y lo senala en errors."""
    plan = crear_plan(user_headers, name="Plan sin campo file")

    respuesta = requests.post(
        f"{api_url}/plans/{plan['id']}/files",
        headers=user_headers,
        data={"otro": "valor"},
        timeout=TIMEOUT,
    )

    assert respuesta.status_code == 400
    assert respuesta.json()["errors"]["file"] == ["Es obligatorio."]


@pytest.mark.integration
def test_download_returns_the_same_bytes_and_attachment_headers(
    api_url: str,
    user_headers: Dict[str, str],
    crear_plan: Callable[..., Dict[str, Any]],
    png_valido: bytes,
) -> None:
    """La descarga devuelve el archivo intacto, como adjunto y sin adivinar el tipo."""
    plan = crear_plan(user_headers, name="Plan para descargar")
    adjunto = subir(
        api_url,
        plan["id"],
        user_headers,
        ("comida.png", png_valido, "image/png"),
    ).json()

    respuesta = requests.get(
        f"{api_url}/plans/{plan['id']}/files/{adjunto['id']}",
        headers=user_headers,
        timeout=TIMEOUT,
    )

    assert respuesta.status_code == 200
    assert respuesta.content == png_valido
    assert respuesta.headers["Content-Type"] == "image/png"
    assert respuesta.headers["X-Content-Type-Options"] == "nosniff"
    assert respuesta.headers["Content-Disposition"] == (
        "attachment; filename*=UTF-8''comida.png"
    )


@pytest.mark.integration
def test_listing_counts_every_upload(
    api_url: str,
    user_headers: Dict[str, str],
    crear_plan: Callable[..., Dict[str, Any]],
    png_valido: bytes,
    pdf_valido: bytes,
) -> None:
    """El listado y X-Total-Count reflejan los dos adjuntos subidos."""
    plan = crear_plan(user_headers, name="Plan con dos adjuntos")
    subir(api_url, plan["id"], user_headers, ("uno.png", png_valido, "image/png"))
    subir(api_url, plan["id"], user_headers, ("dos.pdf", pdf_valido, "application/pdf"))

    respuesta = requests.get(
        f"{api_url}/plans/{plan['id']}/files",
        headers=user_headers,
        timeout=TIMEOUT,
    )

    assert respuesta.status_code == 200
    assert respuesta.headers["X-Total-Count"] == "2"
    assert sorted(a["name"] for a in respuesta.json()) == ["dos.pdf", "uno.png"]


@pytest.mark.integration
def test_delete_removes_the_attachment(
    api_url: str,
    user_headers: Dict[str, str],
    crear_plan: Callable[..., Dict[str, Any]],
    png_valido: bytes,
) -> None:
    """Borrar un adjunto lo quita del listado y deja de poder descargarse."""
    plan = crear_plan(user_headers, name="Plan para borrar adjunto")
    adjunto = subir(
        api_url,
        plan["id"],
        user_headers,
        ("borrame.png", png_valido, "image/png"),
    ).json()

    borrado = requests.delete(
        f"{api_url}/plans/{plan['id']}/files/{adjunto['id']}",
        headers=user_headers,
        timeout=TIMEOUT,
    )
    lista = requests.get(
        f"{api_url}/plans/{plan['id']}/files",
        headers=user_headers,
        timeout=TIMEOUT,
    )
    descarga = requests.get(
        f"{api_url}/plans/{plan['id']}/files/{adjunto['id']}",
        headers=user_headers,
        timeout=TIMEOUT,
    )

    assert borrado.status_code == 200
    assert lista.json() == []
    assert descarga.status_code == 404


@pytest.mark.integration
def test_unknown_attachment_returns_404(
    api_url: str,
    user_headers: Dict[str, str],
    crear_plan: Callable[..., Dict[str, Any]],
) -> None:
    """Pedir un adjunto que no existe en un plan propio responde 404."""
    plan = crear_plan(user_headers, name="Plan sin ese adjunto")

    respuesta = requests.get(
        f"{api_url}/plans/{plan['id']}/files/file-que-no-existe",
        headers=user_headers,
        timeout=TIMEOUT,
    )

    assert respuesta.status_code == 404
    assert respuesta.json()["message"] == NO_ENCONTRADO


@pytest.mark.integration
@pytest.mark.parametrize("metodo", ["get", "post"])
def test_files_of_unknown_plan_return_404(
    api_url: str,
    user_headers: Dict[str, str],
    metodo: str,
) -> None:
    """Listar o subir adjuntos de un plan inexistente responde 404."""
    respuesta = requests.request(
        metodo,
        f"{api_url}/plans/plan-que-no-existe/files",
        headers=user_headers,
        timeout=TIMEOUT,
    )

    assert respuesta.status_code == 404
    assert respuesta.json()["message"] == NO_ENCONTRADO


@pytest.mark.integration
@pytest.mark.parametrize("metodo", ["get", "post"])
def test_files_of_a_plan_of_another_owner_return_403(
    api_url: str,
    user_headers: Dict[str, str],
    admin_headers: Dict[str, str],
    crear_plan: Callable[..., Dict[str, Any]],
    metodo: str,
) -> None:
    """Los adjuntos heredan la regla de dueno: 403 sobre un plan ajeno."""
    ajeno = crear_plan(admin_headers, name="Plan ajeno con adjuntos")

    respuesta = requests.request(
        metodo,
        f"{api_url}/plans/{ajeno['id']}/files",
        headers=user_headers,
        timeout=TIMEOUT,
    )

    assert respuesta.status_code == 403
    assert respuesta.json()["message"] == PLAN_AJENO
