"""Local testing without a public URL.

Long-polls Telegram's getUpdates and forwards each update to the local
Worker (`uv run pywrangler dev`) exactly as Telegram's webhook would.
Reads TELEGRAM_BOT_TOKEN and WEBHOOK_SECRET from .dev.vars.

Usage: uv run python scripts/local_poll.py [http://localhost:8787]
Note: getUpdates only works while no webhook is set (deleteWebhook first).
"""

import json
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def load_dev_vars() -> dict[str, str]:
    values = {}
    for line in (ROOT / ".dev.vars").read_text().splitlines():
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            key, value = line.split("=", 1)
            values[key.strip()] = value.strip().strip('"')
    return values


def main() -> None:
    worker_url = sys.argv[1] if len(sys.argv) > 1 else "http://localhost:8787"
    env = load_dev_vars()
    api = f"https://api.telegram.org/bot{env['TELEGRAM_BOT_TOKEN']}"
    offset = 0
    print(f"Polling Telegram and forwarding updates to {worker_url} (Ctrl+C to stop)")
    while True:
        try:
            with urllib.request.urlopen(f"{api}/getUpdates?timeout=30&offset={offset}", timeout=40) as resp:
                updates = json.load(resp)["result"]
        except urllib.error.HTTPError as err:
            print(f"getUpdates failed: {err.code} {err.read().decode()}")
            time.sleep(5)
            continue
        except OSError as err:
            print(f"getUpdates error: {err}")
            time.sleep(5)
            continue

        for update in updates:
            offset = update["update_id"] + 1
            text = (update.get("message") or {}).get("text")
            req = urllib.request.Request(
                worker_url,
                data=json.dumps(update).encode(),
                headers={
                    "Content-Type": "application/json",
                    "X-Telegram-Bot-Api-Secret-Token": env["WEBHOOK_SECRET"],
                },
                method="POST",
            )
            try:
                with urllib.request.urlopen(req, timeout=60) as resp:
                    print(f"{text!r} -> worker {resp.status}")
            except urllib.error.HTTPError as err:
                print(f"{text!r} -> worker {err.code}")
            except OSError as err:
                print(f"{text!r} -> worker unreachable: {err}")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        pass
