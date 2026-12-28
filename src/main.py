import json
import os
from datetime import datetime, timezone
from pathlib import Path

from src.checker import check_target
from src.notifier import send_alert

CONFIG_PATH = Path("config/targets.json")
STATE_PATH = Path("data/state.json")
SSL_WARNING_DAYS = int(os.getenv("SSL_WARNING_DAYS", "14"))


def load_json(path: Path, default):
    if not path.exists():
        return default
    with path.open("r", encoding="utf-8-sig") as f:
        return json.load(f)


def save_json(path: Path, data) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)
        f.write("\n")


def main() -> None:
    targets = load_json(CONFIG_PATH, [])
    if not targets:
        print("No targets found in config/targets.json")
        return

    previous_state = load_json(STATE_PATH, {})
    current_state = {}
    checked_at = datetime.now(timezone.utc).isoformat()
    today = checked_at[:10]

    for target in targets:
        name = target.get("name", target["url"])
        url = target["url"]
        print(f"Checking {name} ({url})...")

        result = check_target(target)
        prev = previous_state.get(url, {})
        prev_up = prev.get("is_up")
        prev_status_str = (
            "UP" if prev_up is True else ("DOWN" if prev_up is False else None)
        )

        last_ssl_alert = prev.get("last_ssl_alert_day")
        should_alert_state = (prev_up is not None and prev_up != result.ok) or (
            prev_up is None and not result.ok
        )
        should_alert_ssl = (
            result.ssl_days_remaining is not None
            and result.ssl_days_remaining <= SSL_WARNING_DAYS
            and last_ssl_alert != today
        )

        if should_alert_state:
            send_alert(result, previous_status=prev_status_str)
            if should_alert_ssl:
                last_ssl_alert = today
        elif should_alert_ssl:
            send_alert(result, previous_status=prev_status_str)
            last_ssl_alert = today
        elif (
            result.ssl_days_remaining is None
            or result.ssl_days_remaining > SSL_WARNING_DAYS
        ):
            last_ssl_alert = None

        current_state[url] = {
            "name": name,
            "url": url,
            "is_up": result.ok,
            "status_code": result.status_code,
            "latency_ms": result.latency_ms,
            "ssl_days_remaining": result.ssl_days_remaining,
            "error": result.error,
            "last_checked": checked_at,
            "last_ssl_alert_day": last_ssl_alert,
        }

        status_label = "UP" if result.ok else "DOWN"
        print(
            f"  -> {status_label} | code={result.status_code} "
            f"| latency={result.latency_ms}ms | ssl={result.ssl_days_remaining}d"
        )

    save_json(STATE_PATH, current_state)
    print(f"State saved to {STATE_PATH}")


if __name__ == "__main__":
    main()
