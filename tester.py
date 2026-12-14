
import socket
import time
import re
from pathlib import Path
from urllib.parse import urlparse, parse_qs

ROOT = Path(__file__).parent
INPUT_FILE = ROOT / "collected-vless.txt"
OUTPUT_FILE = ROOT / "tested-vless.txt"

TIMEOUT = 4


def get_server(config):
    try:
        parsed = urlparse(config.strip())
        host = parsed.hostname
        port = parsed.port

        if not host or not port:
            return None, None

        return host, port

    except Exception:
        return None, None


def test_server(host, port):
    start = time.perf_counter()

    try:
        with socket.create_connection(
            (host, port),
            timeout=TIMEOUT
        ):
            elapsed = (time.perf_counter() - start) * 1000
            return round(elapsed, 2)

    except Exception:
        return None


def main():
    if not INPUT_FILE.exists():
        print("Input file not found")
        return

    configs = INPUT_FILE.read_text(
        encoding="utf-8"
    ).splitlines()

    results = []

    for config in configs:
        host, port = get_server(config)

        if not host or not port:
            continue

        latency = test_server(host, port)

        if latency is not None:
            results.append((latency, config))
            print(f"Server reachable: {host} - {latency} ms")
        else:
            print(f"Server unreachable: {host}")

    results.sort(key=lambda item: item[0])

    OUTPUT_FILE.write_text(
        "\n".join(config for _, config in results),
        encoding="utf-8"
    )

    print(f"Reachable servers: {len(results)}")


if __name__ == "__main__":
    main()
