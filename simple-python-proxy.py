#!/usr/bin/env python3
"""
SOCKS5 to HTTP proxy bridge.

Use this when a client supports HTTP proxy settings but your upstream proxy is
SOCKS5. This server accepts HTTP proxy traffic and forwards it through SOCKS5.
"""

import select
from http.server import BaseHTTPRequestHandler, HTTPServer
from socketserver import ThreadingMixIn
from urllib.parse import urlsplit

import socks

UPSTREAM_SOCKS5_HOST = "127.0.0.1"
UPSTREAM_SOCKS5_PORT = 60000
LISTEN_HOST = "0.0.0.0"
LISTEN_PORT = 8080

class ProxyHandler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def log_message(self, format, *args):
        # Keep output concise when serving many requests.
        return

    def do_GET(self):
        self.proxy_request()
    
    def do_POST(self):
        self.proxy_request()
    
    def do_CONNECT(self):
        self.proxy_connect()
    
    def proxy_request(self):
        try:
            remote = socks.socksocket()
            remote.set_proxy(socks.SOCKS5, UPSTREAM_SOCKS5_HOST, UPSTREAM_SOCKS5_PORT)

            host, port, upstream_path = self._resolve_upstream_target()
            remote.connect((host, port))

            request_line = f"{self.command} {upstream_path} HTTP/1.1\r\n"
            remote.sendall(request_line.encode("utf-8", errors="ignore"))

            for header, value in self.headers.items():
                if header.lower() == "proxy-connection":
                    continue
                remote.sendall(f"{header}: {value}\r\n".encode("utf-8", errors="ignore"))

            remote.sendall(b"\r\n")

            if "Content-Length" in self.headers:
                content_length = int(self.headers["Content-Length"])
                body = self.rfile.read(content_length)
                remote.sendall(body)

            while True:
                response = remote.recv(4096)
                if not response:
                    break
                self.wfile.write(response)

            remote.close()
        except Exception as e:
            print(f"Error: {e}")
            self.send_error(500)

    def _resolve_upstream_target(self):
        """Resolve host/port and normalize request path for upstream server."""
        host_header = self.headers.get("Host", "")
        host = ""
        port = 80

        if self.path.startswith("http://") or self.path.startswith("https://"):
            parsed = urlsplit(self.path)
            host = parsed.hostname or ""
            port = parsed.port or (443 if parsed.scheme == "https" else 80)
            normalized_path = parsed.path or "/"
            if parsed.query:
                normalized_path += f"?{parsed.query}"
            return host, port, normalized_path

        # Origin-form requests often include host in Host header.
        if host_header:
            if ":" in host_header:
                host, raw_port = host_header.rsplit(":", 1)
                try:
                    port = int(raw_port)
                except ValueError:
                    port = 80
            else:
                host = host_header

        normalized_path = self.path if self.path.startswith("/") else f"/{self.path}"
        return host, port, normalized_path
    
    def proxy_connect(self):
        try:
            # Handle HTTPS CONNECT method
            host, port = self.path.split(':')
            
            # Create SOCKS5 connection
            s = socks.socksocket()
            s.set_proxy(socks.SOCKS5, UPSTREAM_SOCKS5_HOST, UPSTREAM_SOCKS5_PORT)
            s.connect((host, int(port)))
            
            # Send 200 Connection established
            self.send_response(200, "Connection established")
            self.send_header("Proxy-agent", "Python-Proxy")
            self.end_headers()
            
            # Tunnel data
            self._tunnel_data(s)
            
        except Exception as e:
            print(f"CONNECT Error: {e}")
            self.send_error(500)
    
    def _tunnel_data(self, remote_socket):
        sockets = [self.connection, remote_socket]
        while True:
            rlist, _, _ = select.select(sockets, [], [])
            for sock in rlist:
                data = sock.recv(4096)
                if not data:
                    return
                if sock is self.connection:
                    remote_socket.send(data)
                else:
                    self.wfile.write(data)

class ThreadedHTTPServer(ThreadingMixIn, HTTPServer):
    pass

if __name__ == "__main__":
    try:
        import socks
    except ImportError:
        print("Installing PySocks library...")
        import subprocess
        subprocess.check_call(["pip", "install", "PySocks"])
        import socks
    
    print(f"Starting HTTP to SOCKS5 proxy on {LISTEN_HOST}:{LISTEN_PORT}...")
    print(f"Upstream SOCKS5: {UPSTREAM_SOCKS5_HOST}:{UPSTREAM_SOCKS5_PORT}")
    
    server = ThreadedHTTPServer((LISTEN_HOST, LISTEN_PORT), ProxyHandler)
    server.serve_forever()
