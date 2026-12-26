from dataclasses import dataclass
from datetime import datetime, timezone
import socket
import ssl
import time
from urllib.parse import urlparse
import requests


@dataclass
class CheckResult:
    name: str
    url: str
    ok: bool
    status_code: int | None
    latency_ms: float | None
    ssl_days_remaining: int | None = None
    error: str | None = None


def get_ssl_days_remaining(url: str, timeout: float = 10.0) -> int | None:
    parsed = urlparse(url)
    if parsed.scheme != "https" or not parsed.hostname:
        return None

    host = parsed.hostname
    port = parsed.port or 443
    context = ssl.create_default_context()

    with socket.create_connection((host, port), timeout=timeout) as sock:
        with context.wrap_socket(sock, server_hostname=host) as ssock:
            cert = ssock.getpeercert()

    not_after = cert.get("notAfter") if cert else None
    if not not_after:
        return None

    expiry = datetime.strptime(not_after, "%b %d %H:%M:%S %Y %Z").replace(tzinfo=timezone.utc)
    now = datetime.now(timezone.utc)
    return (expiry - now).days


def check_target(target: dict, default_timeout: float = 10.0) -> CheckResult:
    name = target.get("name", target["url"])
    url = target["url"]
    expected_status = target.get("expected_status", 200)
    timeout = target.get("timeout", default_timeout)

    ssl_days: int | None = None
    ssl_error: str | None = None
    if url.startswith("https://"):
        try:
            ssl_days = get_ssl_days_remaining(url, timeout=timeout)
        except (OSError, ssl.SSLError, ValueError) as exc:
            ssl_error = f"SSL check failed: {exc}"

    start = time.perf_counter()
    try:
        resp = requests.get(url, timeout=timeout)
        elapsed_ms = round((time.perf_counter() - start) * 1000, 2)
        ok = resp.status_code == expected_status and ssl_error is None

        errors = []
        if resp.status_code != expected_status:
            errors.append(f"Unexpected status {resp.status_code} (expected {expected_status})")
        if ssl_error:
            errors.append(ssl_error)

        return CheckResult(
            name=name,
            url=url,
            ok=ok,
            status_code=resp.status_code,
            latency_ms=elapsed_ms,
            ssl_days_remaining=ssl_days,
            error=" | ".join(errors) if errors else None,
        )
    except requests.RequestException as exc:
        elapsed_ms = round((time.perf_counter() - start) * 1000, 2)
        err_msg = str(exc) if not ssl_error else f"{ssl_error} | {exc}"
        return CheckResult(
            name=name,
            url=url,
            ok=False,
            status_code=None,
            latency_ms=elapsed_ms,
            ssl_days_remaining=ssl_days,
            error=err_msg,
        )
