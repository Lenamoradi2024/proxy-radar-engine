
import os
import json
import hashlib
import requests
from pathlib import Path
from datetime import datetime, timezone

ROOT = Path(__file__).parent
CONFIG_FILE = ROOT / "selected-vless.txt"
HISTORY_FILE = ROOT / "v2ray-history.json"

BOT_TOKEN = os.environ["TELEGRAM_BOT_TOKEN"]
CHAT_ID = os.environ["TELEGRAM_CHAT_ID"]

SUBSCRIPTION_URL = (
    "https://raw.githubusercontent.com/"
    "Lenamoradi2024/proxy-radar-engine/"
    "main/v2ray-subscription.txt"
)


def config_id(config):
    return hashlib.sha256(
        config.strip().encode("utf-8")
    ).hexdigest()


def main():
    configs = [
        line.strip()
        for line in CONFIG_FILE.read_text(encoding="utf-8").splitlines()
        if line.strip().startswith("vless://")
    ][:3]

    if not configs:
        print("No configs selected")
        return

    if not Path(SUBSCRIPTION_URL).exists():
        pass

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

    if HISTORY_FILE.exists():
        history = json.loads(
            HISTORY_FILE.read_text(encoding="utf-8")
        )
    else:
        history = {"published": []}

    published = set(history.get("published", []))

    for config in configs:
        published.add(config_id(config))

    history["published"] = sorted(published)
    history["last_publish_date"] = datetime.now(
        timezone.utc
    ).date().isoformat()

    history["daily_count"] = history.get(
        "daily_count", 0
    ) + 1

    HISTORY_FILE.write_text(
        json.dumps(history, ensure_ascii=False, indent=2),
        encoding="utf-8"
    )

    print("Message sent and history updated")


if __name__ == "__main__":
    main()
