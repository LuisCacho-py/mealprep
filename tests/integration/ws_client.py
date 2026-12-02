"""Cliente de apoyo para escuchar el canal WebSocket de la API durante las pruebas.

El canal publica mensajes JSON con la forma
``{"event": "plan:created", "data": {...}, "actorId": "usr-...", "at": "ISO"}``.

La escucha corre en un hilo aparte y los mensajes se entregan por una cola, de modo
que la espera es por evento con un limite de tiempo y nunca con pausas fijas.
"""

from __future__ import annotations

import json
import queue
import threading
import time
from typing import Any, Dict, List, Optional

from websocket import WebSocketException, create_connection

CONNECT_TIMEOUT = 10
DEFAULT_WAIT = 5.0


class RealtimeListener:
    """Mantiene abierto un canal WebSocket y acumula los eventos que llegan.

    El servidor rechaza el ``upgrade`` con 403 cuando recibe un ``Origin`` que no
    esta en ``CORS_ORIGIN`` (ver ``api/realtime.cjs``). ``websocket-client`` envia
    ese encabezado por omision, asi que aqui se suprime: una herramienta que no es
    navegador se conecta sin ``Origin``.
    """

    def __init__(self, url: str, timeout: int = CONNECT_TIMEOUT) -> None:
        self._conexion = create_connection(url, timeout=timeout, suppress_origin=True)
        self._cola: "queue.Queue[Dict[str, Any]]" = queue.Queue()
        self._vistos: List[Dict[str, Any]] = []
        self._hilo = threading.Thread(target=self._escuchar, daemon=True)
        self._hilo.start()

    def _escuchar(self) -> None:
        """Pasa cada mensaje recibido a la cola hasta que el canal se cierra."""
        try:
            while True:
                self._cola.put(json.loads(self._conexion.recv()))
        except (WebSocketException, OSError, ValueError):
            pass

    def esperar(
        self,
        evento: str,
        plan_id: Optional[str] = None,
        limite: float = DEFAULT_WAIT,
    ) -> Optional[Dict[str, Any]]:
        """Devuelve el primer mensaje del evento pedido, o ``None`` si no llega.

        Si se pasa ``plan_id`` solo cuenta el mensaje cuyo ``data.id`` coincide, para
        que una prueba no se quede con un evento de otra.
        """
        fin = time.monotonic() + limite
        while True:
            for mensaje in self._vistos:
                if self._coincide(mensaje, evento, plan_id):
                    return mensaje
            restante = fin - time.monotonic()
            if restante <= 0:
                return None
            try:
                self._vistos.append(self._cola.get(timeout=restante))
            except queue.Empty:
                return None

    @staticmethod
    def _coincide(mensaje: Dict[str, Any], evento: str, plan_id: Optional[str]) -> bool:
        """Indica si el mensaje es del evento buscado y, si se pide, del plan buscado."""
        if mensaje.get("event") != evento:
            return False
        if plan_id is None:
            return True
        datos = mensaje.get("data") or {}
        return str(datos.get("id")) == str(plan_id)

    def eventos(self) -> List[str]:
        """Nombres de los eventos ya entregados por la cola."""
        return [str(mensaje.get("event")) for mensaje in self._vistos]

    def close(self) -> None:
        """Cierra el canal y espera a que termine el hilo de escucha."""
        try:
            self._conexion.close()
        except (WebSocketException, OSError):
            pass
        self._hilo.join(timeout=2)
