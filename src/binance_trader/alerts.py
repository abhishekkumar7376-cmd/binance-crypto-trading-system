from __future__ import annotations

import requests


def send_telegram_message(token: str, chat_id: str, message: str, timeout: float = 10) -> bool:
    if not token or not chat_id:
        return False
    response = requests.post(
        f"https://api.telegram.org/bot{token}/sendMessage",
        json={"chat_id": chat_id, "text": message, "disable_web_page_preview": True},
        timeout=timeout,
    )
    response.raise_for_status()
    payload = response.json()
    return bool(payload.get("ok"))
