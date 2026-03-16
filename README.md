# SOCKS5 to HTTP Proxy Bridge

A practical networking utility that exposes a local HTTP proxy and forwards traffic through an upstream SOCKS5 proxy.

This project was built to let devices that only support HTTP proxy settings (for example, mobile devices) use an existing SOCKS5 endpoint.

## Problem Solved

Some clients support HTTP proxy configuration but not SOCKS5. This bridge translates HTTP proxy traffic to SOCKS5 so the same upstream tunnel can be reused.

## Architecture

Client Device -> HTTP Proxy Bridge (this project) -> Upstream SOCKS5 Proxy -> Internet

Default ports:

- HTTP listen: `0.0.0.0:8080`
- SOCKS5 upstream: `127.0.0.1:60000`

## Features

- Handles HTTP methods (`GET`, `POST`) through SOCKS5 upstream
- Handles HTTPS tunneling via `CONNECT`
- Multi-client support with threaded server
- Command-line startup helper with pre-flight checks
- Suitable for LAN testing workflows

## Tech Stack

- Python 3
- Standard library HTTP server and sockets
- PySocks

## Files

- `simple-python-proxy.py`: Core HTTP-to-SOCKS5 bridge server
- `start-proxy.py`: Startup helper and dependency/preflight checks
- `3proxy.cfg`: Optional 3proxy sample config

## Quick Start

1. Install dependencies:

```bash
pip install -r requirements.txt
```

2. Ensure your SOCKS5 proxy is running (default `127.0.0.1:60000`).

3. Start the bridge:

```bash
python start-proxy.py
```

4. Configure your device HTTP proxy:

- Server: your machine LAN IP
- Port: `8080`

## Configuration

You can edit constants in scripts to change ports or upstream host.

- Upstream SOCKS5 host/port in `simple-python-proxy.py`
- Listen host/port in `simple-python-proxy.py`

## Security Notes

- This tool is for authorized testing and private networking use.
- Do not expose the bridge publicly without authentication and firewall controls.
- Keep usage compliant with network policies and local laws.

## Portfolio Notes

This is a systems/networking utility project focused on protocol bridging, local network integration, and practical troubleshooting.
