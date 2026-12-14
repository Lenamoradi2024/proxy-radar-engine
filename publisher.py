
import os
import json
import base64
import hashlib
import requests
import subprocess
from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo

ROOT = Path(__file__).parent

CONFIG_FILE = ROOT / "selected-vless.txt"
SUBSCRIPTION_FILE = ROOT / "v2ray-subscription.txt"
HISTORY_FILE = ROOT / "v2ray-history.json"

BOT_TOKEN = os.environ["TELEGRAM_BOT_TOKEN"]
CHAT_ID = os.environ["TELEGRAM_CHAT_ID"]

TEHRAN = ZoneInfo("Asia/Tehran")
MAX_CONFIGS = 3
MAX_DAILY_POSTS = 5

SUBSCRIPTION_URL = (
    "https://raw.githubusercontent.com/"
    "Lenamoradi2024/proxy-radar-engine/"
    "main/v2ray-subscription.txt"
)

def config_id(config):
    return hashlib.sha256(
        config.strip().encode("utf-8")
    ).hexdigest()

def load_history():
    if not HISTORY_FILE.exists():
        return {"published": [], "last_publish_date": "", "daily_count": 0}

    data = json.loads(HISTORY_FILE.read_text(encoding="utf-8"))
    return data

def save_to_github(files):
    subprocess.run(
        ["git", "config", "user.name", "Proxy Radar Bot"],
        check=True
    )
    subprocess.run(
        ["git", "config", "user.email", "actions@users.noreply.github.com"],
        check=True
    )
    subprocess.run(["git", "add", *files], check=True)

    result = subprocess.run(
        ["git", "diff", "--cached", "--quiet"]
    )

    if result.returncode == 1:
        subprocess.run(
            ["git", "commit", "-m", "Update V2Ray subscription and history"],
            check=True
        )
        subprocess.run(["git", "push"], check=True)

def main():
    now = datetime.now(TEHRAN)
    today = now.date().isoformat()

    history = load_history()

    if history.get("last_publish_date") != today:
        history["daily_count"] = 0

    if history.get("daily_count", 0) >= MAX_DAILY_POSTS:
        print("Daily publishing limit reached")
        return

    if not CONFIG_FILE.exists():
        print("Selected configs file not found")
        return

    configs = [
        line.strip()
        for line in CONFIG_FILE.read_text(encoding="utf-8").splitlines()
        if line.strip().lower().startswith("vless://")
    ]

    published = set(history.get("published", []))
    selected = []
    selected_ids = set()

    for config in configs:
        identifier = config_id(config)

        if identifier in published or identifier in selected_ids:
            continue

        selected.append(config)
        selected_ids.add(identifier)

        if len(selected) == MAX_CONFIGS:
            break

    if not selected:
        print("No new configs available")
        return

    subscription = base64.b64encode(
        "\n".join(selected).encode("utf-8")
    ).decode("ascii")

    SUBSCRIPTION_FILE.write_text(
        subscription,
        encoding="utf-8"
    )

    save_to_github(["v2ray-subscription.txt"])

    message = (
        "🔥⚡ <b>PROXY RADAR</b> ⚡🔥\n\n"
        "🚀 کانفیگ‌های رایگان VLESS\n"
        "🚀 FREE VLESS CONFIGS\n\n"
        "📋 برای دریافت و به‌روزرسانی کانفیگ‌ها، "
        "لینک اشتراک را کپی کنید.\n\n"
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

    published.update(selected_ids)

    history["published"] = sorted(published)
    history["last_publish_date"] = today
    history["daily_count"] = history.get("daily_count", 0) + 1

    HISTORY_FILE.write_text(
        json.dumps(history, ensure_ascii=False, indent=2),
        encoding="utf-8"
    )

    save_to_github(["v2ray-history.json"])

    print("Publication completed successfully")

if __name__ == "__main__":
    main()
