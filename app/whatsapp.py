"""Envío de mensajes: mock local para demo y Cloud API para producción."""
from __future__ import annotations

import httpx

from .config import Settings

GRAPH_URL = "https://graph.facebook.com/v21.0/{phone_id}/messages"


class Sender:
    def send_text(self, to: str, text: str) -> None:
        raise NotImplementedError

    def send_buttons(self, to: str, text: str, buttons: list[str]) -> None:
        raise NotImplementedError


class MockSender(Sender):
    """No toca la red: imprime y acumula lo enviado en outbox."""

    def __init__(self) -> None:
        self.outbox: list[dict] = []

    def send_text(self, to: str, text: str) -> None:
        print(f"[MOCK -> {to}] {text}")
        self.outbox.append({"to": to, "text": text, "buttons": []})

    def send_buttons(self, to: str, text: str, buttons: list[str]) -> None:
        print(f"[MOCK -> {to}] {text} | botones: {', '.join(buttons)}")
        self.outbox.append({"to": to, "text": text, "buttons": list(buttons)})


class CloudSender(Sender):
    """POST real a WhatsApp Cloud API v21.0."""

    def __init__(self, token: str, phone_id: str, timeout: float = 10.0) -> None:
        if not token or not phone_id:
            raise ValueError("WHATSAPP_TOKEN y WHATSAPP_PHONE_ID son obligatorios en modo cloud")
        self.token = token
        self.phone_id = phone_id
        self.timeout = timeout

    def _post(self, payload: dict) -> None:
        response = httpx.post(
            GRAPH_URL.format(phone_id=self.phone_id),
            json=payload,
            headers={"Authorization": f"Bearer {self.token}"},
            timeout=self.timeout,
        )
        response.raise_for_status()

    def send_text(self, to: str, text: str) -> None:
        self._post({
            "messaging_product": "whatsapp",
            "to": to,
            "type": "text",
            "text": {"body": text},
        })

    def send_buttons(self, to: str, text: str, buttons: list[str]) -> None:
        self._post({
            "messaging_product": "whatsapp",
            "to": to,
            "type": "interactive",
            "interactive": {
                "type": "button",
                "body": {"text": text},
                "action": {
                    "buttons": [
                        {"type": "reply", "reply": {"id": f"btn-{i}", "title": b[:20]}}
                        for i, b in enumerate(buttons[:3])
                    ]
                },
            },
        })


def build_sender(settings: Settings) -> Sender:
    if settings.mode == "cloud":
        return CloudSender(settings.token, settings.phone_id)
    return MockSender()
