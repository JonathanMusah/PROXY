import socket
import subprocess
import sys

UPSTREAM_HOST = "127.0.0.1"
UPSTREAM_PORT = 60000
HTTP_PROXY_PORT = 8080


def get_lan_ip() -> str:
    """Return best-effort LAN IP for setup instructions."""
    probe = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        probe.connect(("8.8.8.8", 80))
        return probe.getsockname()[0]
    except OSError:
        return "127.0.0.1"
    finally:
        probe.close()


def ensure_pysocks() -> bool:
    try:
        import socks  # noqa: F401
        return True
    except ImportError:
        print("[i] PySocks not found. Installing...")
        try:
            subprocess.check_call([sys.executable, "-m", "pip", "install", "PySocks"])
            return True
        except subprocess.CalledProcessError as exc:
            print(f"[x] Failed to install PySocks: {exc}")
            return False


def test_upstream_socks5() -> bool:
    """Validate upstream SOCKS5 endpoint is reachable."""
    try:
        import socks

        client = socks.socksocket()
        client.set_proxy(socks.SOCKS5, UPSTREAM_HOST, UPSTREAM_PORT)
        client.settimeout(5)
        client.connect(("httpbin.org", 80))
        client.close()
        print(f"[ok] Upstream SOCKS5 is reachable at {UPSTREAM_HOST}:{UPSTREAM_PORT}")
        return True
    except Exception as exc:
        print(f"[x] Upstream SOCKS5 check failed: {exc}")
        return False


def main() -> int:
    print("=== SOCKS5 to HTTP Proxy Bridge ===")

    if not ensure_pysocks():
        return 1

    if not test_upstream_socks5():
        print("[!] Start your SOCKS5 proxy first, then rerun this script.")
        return 1

    lan_ip = get_lan_ip()
    print("\n[i] Starting HTTP proxy bridge...")
    print(f"[i] HTTP Proxy: {lan_ip}:{HTTP_PROXY_PORT}")
    print(f"[i] Upstream SOCKS5: {UPSTREAM_HOST}:{UPSTREAM_PORT}")
    print("[i] Press Ctrl+C to stop.\n")

    return subprocess.call([sys.executable, "simple-python-proxy.py"])


if __name__ == "__main__":
    raise SystemExit(main())
