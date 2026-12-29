"""Notification only. Approving happens in the dashboard, never from Telegram."""
import logging
import os

import httpx


def notify(text: str) -> bool:
    token, chat = os.environ.get("TELEGRAM_BOT_TOKEN"), os.environ.get("TELEGRAM_CHAT_ID")
    if not token or not chat:
        return False
    try:
        res = httpx.post(f"https://api.telegram.org/bot{token}/sendMessage",
                         json={"chat_id": chat, "text": text[:4000]}, timeout=10)
    except httpx.HTTPError as e:
        # log the type only: the error text can contain the token
        logging.warning("Telegram failed: %s", type(e).__name__)
        return False
    if res.status_code != 200:
        logging.warning("Telegram HTTP %s", res.status_code)
    return res.status_code == 200
