
import base64
import hashlib
import requests
import re
from pathlib import Path

ROOT = Path(__file__).parent
SOURCE_FILE = ROOT / "sources.txt"
OUTPUT_FILE = ROOT / "collected-vless.txt"

HEADERS = {
    "User-Agent": "Mozilla/5.0 ProxyRadar/1.0"
}

TIMEOUT = 20

def fetch_source(url):
    try:
        response = requests.get(
            url.strip(),
            headers=HEADERS,
            timeout=TIMEOUT
        )
        response.raise_for_status()

        content = response.text.strip()

        # Decode Base64 subscriptions when needed
        if "vless://" not in content.lower():
            try:
                decoded = base64.b64decode(
                    content + "=" * (-len(content) % 4)
                ).decode("utf-8", errors="ignore")

                if "vless://" in decoded.lower():
                    content = decoded
            except Exception:
                pass

        return content

    except Exception as error:
        print(f"Source error: {url} - {error}")
        return ""


def extract_vless(content):
    return re.findall(
        r"vless://[^\s<>\"']+",
        content,
        flags=re.IGNORECASE
    )


def normalize_config(config):
    return config.strip().rstrip("),;]")


def config_id(config):
    return hashlib.sha256(
        normalize_config(config).encode("utf-8")
    ).hexdigest()


def main():
    if not SOURCE_FILE.exists():
        print("sources.txt not found")
        return

    sources = [
        line.strip()
        for line in SOURCE_FILE.read_text(
            encoding="utf-8"
        ).splitlines()
        if line.strip().startswith("http")
    ]

    collected = []
    seen = set()

    for source in sources:
        print(f"Fetching: {source}")

        content = fetch_source(source)

        for config in extract_vless(content):
            config = normalize_config(config)

            if config_id(config) not in seen:
                seen.add(config_id(config))
                collected.append(config)

    OUTPUT_FILE.write_text(
        "\n".join(collected),
        encoding="utf-8"
    )

    print(f"Collected unique VLESS configs: {len(collected)}")


if __name__ == "__main__":
    main()
