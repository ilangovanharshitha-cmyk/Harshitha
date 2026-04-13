"""
TradingView Health Check
Verifies that TradingView is reachable and the connection is healthy.
"""

import sys
import time
import socket
import urllib.request
import urllib.error


TRADINGVIEW_HOST = "www.tradingview.com"
TRADINGVIEW_URL = "https://www.tradingview.com"
HTTP_TIMEOUT = 10  # seconds
TCP_PORT = 443


def tv_health_check() -> dict:
    """
    Verify TradingView connectivity via DNS resolution, TCP handshake, and HTTP response.

    Returns a dict with keys:
        - status:  "healthy" | "unhealthy"
        - checks:  list of individual check results
        - message: human-readable summary
    """
    checks = []

    # 1. DNS resolution
    try:
        ip = socket.gethostbyname(TRADINGVIEW_HOST)
        checks.append({"name": "dns_resolution", "passed": True, "detail": f"Resolved to {ip}"})
    except socket.gaierror as exc:
        checks.append({"name": "dns_resolution", "passed": False, "detail": str(exc)})

    # 2. TCP connection
    try:
        with socket.create_connection((TRADINGVIEW_HOST, TCP_PORT), timeout=HTTP_TIMEOUT):
            checks.append({"name": "tcp_connect", "passed": True, "detail": f"Port {TCP_PORT} open"})
    except (socket.timeout, OSError) as exc:
        checks.append({"name": "tcp_connect", "passed": False, "detail": str(exc)})

    # 3. HTTP/S response
    try:
        start = time.monotonic()
        req = urllib.request.Request(
            TRADINGVIEW_URL,
            headers={"User-Agent": "tv-health-check/1.0"},
        )
        with urllib.request.urlopen(req, timeout=HTTP_TIMEOUT) as resp:
            status_code = resp.status
            elapsed_ms = int((time.monotonic() - start) * 1000)
        passed = 200 <= status_code < 400
        checks.append({
            "name": "http_response",
            "passed": passed,
            "detail": f"HTTP {status_code} in {elapsed_ms}ms",
        })
    except urllib.error.URLError as exc:
        checks.append({"name": "http_response", "passed": False, "detail": str(exc.reason)})
    except Exception as exc:  # noqa: BLE001
        checks.append({"name": "http_response", "passed": False, "detail": str(exc)})

    overall = all(c["passed"] for c in checks)
    return {
        "status": "healthy" if overall else "unhealthy",
        "checks": checks,
        "message": (
            "TradingView is connected and reachable."
            if overall
            else "TradingView connection check failed — see individual checks for details."
        ),
    }


def main() -> int:
    result = tv_health_check()

    print(f"Status : {result['status'].upper()}")
    print(f"Message: {result['message']}")
    print()
    print("Checks:")
    for check in result["checks"]:
        icon = "PASS" if check["passed"] else "FAIL"
        print(f"  [{icon}] {check['name']}: {check['detail']}")

    return 0 if result["status"] == "healthy" else 1


if __name__ == "__main__":
    sys.exit(main())
