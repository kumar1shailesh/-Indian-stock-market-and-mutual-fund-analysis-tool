from __future__ import annotations

import os

from market_ai.plugins.base import NotificationPlugin
from market_ai.plugins.registry import register_plugin


class WebhookNotificationPlugin(NotificationPlugin):
    name = "webhook"

    def __init__(self, url: str | None = None) -> None:
        self.url = url or os.getenv("WEBHOOK_URL")

    def send(self, *, subject: str, body: str, **meta) -> bool:
        if not self.url:
            return False
        import httpx

        try:
            r = httpx.post(self.url, json={"subject": subject, "body": body, **meta}, timeout=10.0)
            return r.is_success
        except Exception:
            return False


register_plugin("notification", "webhook", WebhookNotificationPlugin)
