
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).parent

INPUT_FILE = ROOT / "tested-vless.txt"
HISTORY_FILE = ROOT / "v2ray-history.json"
OUTPUT_FILE = ROOT / "selected-vless.txt"

MAX_CONFIGS = 3


def get_id(config):
    return hashlib.sha256(
        config.strip().encode("utf-8")
    ).hexdigest()


def load_history():
    if not HISTORY_FILE.exists():
        return {"published": []}

    try:
        data = json.loads(
            HISTORY_FILE.read_text(encoding="utf-8")
        )
        return data
    except (json.JSONDecodeError, OSError):
        raise RuntimeError("History file is damaged")


def main():
    if not INPUT_FILE.exists():
        raise FileNotFoundError("Tested configs not found")

    history = load_history()
    published = set(history.get("published", []))

    configs = INPUT_FILE.read_text(
        encoding="utf-8"
    ).splitlines()

    selected = []
    selected_ids = set()

    for config in configs:
        config = config.strip()

        if not config.lower().startswith("vless://"):
            continue

        config_hash = get_id(config)

        if config_hash in published:
            continue

        if config_hash in selected_ids:
            continue

        selected.append(config)
        selected_ids.add(config_hash)

        if len(selected) >= MAX_CONFIGS:
            break

    OUTPUT_FILE.write_text(
        "\n".join(selected),
        encoding="utf-8"
    )

    print(f"New configs selected: {len(selected)}")


if __name__ == "__main__":
    main()
