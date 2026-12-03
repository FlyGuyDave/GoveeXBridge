"""Small UDP client for observed Govee LAN commands."""
from __future__ import annotations

import socket
from typing import Optional

from .protocol import build_govee_envelope, build_razer_envelope


class GoveeClient:
    """Send Govee LAN commands. Dry-run is enabled by default."""

    def __init__(
        self,
        ip: str,
        port: int = 4003,
        *,
        dry_run: bool = True,
        sock: Optional[socket.socket] = None,
    ) -> None:
        self.address = (ip, port)
        self.dry_run = dry_run
        self._socket = sock or socket.socket(socket.AF_INET, socket.SOCK_DGRAM)

    def send_json(self, command: str, data: dict) -> None:
        self._send(build_govee_envelope(command, data))

    def send_razer(self, frame: bytes) -> None:
        self._send(build_razer_envelope(frame))

    def request_status(self) -> None:
        self.send_json("devStatus", {})

    def set_power(self, enabled: bool) -> None:
        self.send_json("turn", {"value": 1 if enabled else 0})

    def _send(self, payload: bytes) -> None:
        if self.dry_run:
            return
        self._socket.sendto(payload, self.address)

    def close(self) -> None:
        self._socket.close()

    def __enter__(self) -> "GoveeClient":
        return self

    def __exit__(self, exc_type, exc, traceback) -> None:
        self.close()
