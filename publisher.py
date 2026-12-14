
import os
import requests
from pathlib import Path

ROOT = Path(__file__).parent
CONFIG_FILE = ROOT / "selected-vless.txt"

BOT_TOKEN = os.environ["TELEGRAM_BOT_TOKEN"]
CHAT_ID = os.environ["TELEGRAM_CHAT_ID"]

SUBSCRIPTION_URL = (
    "https://raw.githubusercontent.com/"
    "Lenamoradi2024/proxy-radar-engine/"
    "main/v2ray-subscription.txt"
)

def main():
    if not CONFIG_FILE.exists():
        raise FileNotFoundError("Selected configs not found")

    configs = [
        line.strip()
        for line in CONFIG_FILE.read_text(encoding="utf-8").splitlines()
        if line.strip().startswith("vless://")
    ]

    if not configs:
        print("No VLESS configs available")
        return

    if len(configs) > 3:
        configs = configs[:3]

    message = (
        "🔥⚡ <b>PROXY RADAR</b> ⚡🔥\n\n"
        "🚀 کانفیگ‌های پرسرعت رایگان\n"
        "🚀 FREE HIGH-SPEED CONFIGS\n\n"
        "برای دریافت و به‌روزرسانی کانفیگ‌ها، "
        "دکمه سبز زیر را بزنید.\n\n"
        "<b>FIND • TEST • CONNECT</b>"
    )

    keyboard = {
        "inline_keyboard": [[
            {
                "text": "📋 کپی لینک اشتراک",
                "copy_text": {"text": SUBSCRIPTION_URL},
                "style": "success"
            }
        ]]
    }

    response = requests.post(
        f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage",
        json={
            "chat_id": CHAT_ID,
            "text": message,
            "parse_mode": "HTML",
            "reply_markup": keyboard
        },
        timeout=30
    )

    response.raise_for_status()

    result = response.json()

    if not result.get("ok"):
        raise RuntimeError(result)

    print("Telegram message sent successfully")


if __name__ == "__main__":
    main()
