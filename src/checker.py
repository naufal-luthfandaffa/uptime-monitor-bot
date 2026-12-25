from dataclasses import dataclass
import time
import requests


@dataclass
class CheckResult:
    name: str
    url: str
    ok: bool
    status_code: int | None
    latency_ms: float | None
    error: str | None = None


def check_target(target: dict, default_timeout: float = 10.0) -> CheckResult:
    name = target.get("name", target["url"])
    url = target["url"]
    expected_status = target.get("expected_status", 200)
    timeout = target.get("timeout", default_timeout)

    start = time.perf_counter()
    try:
        resp = requests.get(url, timeout=timeout)
        elapsed_ms = round((time.perf_counter() - start) * 1000, 2)
        ok = resp.status_code == expected_status
        return CheckResult(
            name=name,
            url=url,
            ok=ok,
            status_code=resp.status_code,
            latency_ms=elapsed_ms,
            error=None if ok else f"Unexpected status {resp.status_code} (expected {expected_status})",
        )
    except requests.RequestException as exc:
        elapsed_ms = round((time.perf_counter() - start) * 1000, 2)
        return CheckResult(
            name=name,
            url=url,
            ok=False,
            status_code=None,
            latency_ms=elapsed_ms,
            error=str(exc),
        )

    