
from pathlib import Path
import hashlib

ROOT = Path(__file__).parent

INPUT_FILE = ROOT / "tested-vless.txt"
OUTPUT_FILE = ROOT / "selected-vless.txt"

MAX_CONFIGS = 3


def get_id(config):
    return hashlib.sha256(
        config.strip().encode("utf-8")
    ).hexdigest()


def main():
    if not INPUT_FILE.exists():
        print("Tested configs not found")
        return

    configs = INPUT_FILE.read_text(
        encoding="utf-8"
    ).splitlines()

    selected = []
    seen = set()

    for config in configs:
        config = config.strip()

        if not config.startswith("vless://"):
            continue

        config_hash = get_id(config)

        if config_hash in seen:
            continue

        seen.add(config_hash)
        selected.append(config)

        if len(selected) == MAX_CONFIGS:
            break

    OUTPUT_FILE.write_text(
        "\n".join(selected),
        encoding="utf-8"
    )

    print(f"Selected configs: {len(selected)}")


if __name__ == "__main__":
    main()
