import os
import requests
from typing import Optional
from .checker import CheckResult


def format_message(result: CheckResult, previous_status: Optional[str] = None) -> str:
    """Format pesan notifikasi berdasarkan status website dan sisa masa aktif SSL."""
    status_emoji = "🟢" if result.is_up else "🔴"
    status_text = "UP" if result.is_up else "DOWN"

    lines = [
        f"{status_emoji} **{result.name}** is **{status_text}**",
        f"• URL: {result.url}",
        f"• Status Code: `{result.status_code}` | Latency: `{result.latency_ms} ms`",
    ]

    if result.ssl_days_remaining is not None:
        ssl_note = " (⚠️ expiring soon!)" if result.ssl_days_remaining <= 14 else ""
        lines.append(f"• SSL Expiry: `{result.ssl_days_remaining} days`{ssl_note}")

    if result.error:
        lines.append(f"• Error: `{result.error}`")

    if previous_status:
        lines.append(f"• State change: `{previous_status}` → `{status_text}`")

    return "\n".join(lines)


def send_discord_alert(message: str, webhook_url: str) -> bool:
    """Kirim pesan ke Discord Webhook."""
    try:
        response = requests.post(
            webhook_url,
            json={"content": message},
            timeout=10,
        )
        return response.status_code in (200, 204)
    except requests.RequestException as exc:
        print(f"[Discord Notifier Error] {exc}")
        return False


def send_telegram_alert(message: str, bot_token: str, chat_id: str) -> bool:
    """Kirim pesan ke Telegram Bot API."""
    url = f"https://api.telegram.org/bot{bot_token}/sendMessage"
    try:
        response = requests.post(
            url,
            json={
                "chat_id": chat_id,
                "text": message,
                "parse_mode": "Markdown",
            },
            timeout=10,
        )
        return response.status_code == 200
    except requests.RequestException as exc:
        print(f"[Telegram Notifier Error] {exc}")
        return False


def send_alert(result: CheckResult, previous_status: Optional[str] = None) -> None:
    """Kirim notifikasi ke channel yang tersedia di environment variables."""
    message = format_message(result, previous_status)

    discord_webhook = os.getenv("DISCORD_WEBHOOK_URL")
    if discord_webhook:
        send_discord_alert(message, discord_webhook)

    tg_token = os.getenv("TELEGRAM_BOT_TOKEN")
    tg_chat_id = os.getenv("TELEGRAM_CHAT_ID")
    if tg_token and tg_chat_id:
        send_telegram_alert(message, tg_token, tg_chat_id)
