#!/usr/bin/env python3
"""serve.py: look at a built public site locally, served the way the bucket serves it.

Cloud Storage's website settings (deploy/gcp/setup.sh: main page index.html, error page 404.html)
behind the load balancer: ``/dir/`` serves ``dir/index.html``; ``/dir`` redirects to ``/dir/`` when
that page exists; anything else missing gets ``404.html`` with status 404. Query strings are
ignored. The response headers are those of headers.txt (the same the backend bucket adds), so a
page that breaks the Content-Security-Policy breaks here too.

    python3 deploy/public_site/serve.py deploy/public_site/out [--port 8085]

Standard library only; GET and HEAD only; nothing outside the folder is served.
"""
from __future__ import annotations

import argparse
import mimetypes
import posixpath
import threading
import urllib.parse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

HERE = Path(__file__).resolve().parent
mimetypes.add_type("font/woff2", ".woff2")
mimetypes.add_type("image/svg+xml", ".svg")
mimetypes.add_type("text/markdown", ".md")
mimetypes.add_type("text/vtt", ".vtt")
mimetypes.add_type("application/yaml", ".yaml")
mimetypes.add_type("application/yaml", ".yml")


def site_headers() -> list[tuple[str, str]]:
    out = []
    for ln in (HERE / "headers.txt").read_text(encoding="utf-8").splitlines():
        if ln.strip() and not ln.lstrip().startswith("#"):
            k, _, v = ln.partition(":")
            out.append((k.strip(), v.strip()))
    return out


def make_handler(root: Path):
    root = root.resolve()
    headers = site_headers()

    class H(BaseHTTPRequestHandler):
        server_version = "c2o-site-local"
        sys_version = ""

        def log_message(self, *a):  # quiet
            pass

        def _send(self, code: int, body: bytes, ctype: str, extra: dict | None = None, head: bool = False):
            self.send_response(code)
            for k, v in headers:
                self.send_header(k, v)
            self.send_header("Content-Type", ctype)
            self.send_header("Content-Length", str(len(body)))
            for k, v in (extra or {}).items():
                self.send_header(k, v)
            self.end_headers()
            if not head:
                self.wfile.write(body)

        def _file(self, p: Path) -> tuple[bytes, str]:
            ctype = mimetypes.guess_type(p.name)[0] or "application/octet-stream"
            if ctype.startswith("text/") or ctype in ("application/javascript", "application/json", "image/svg+xml"):
                ctype += "; charset=utf-8"
            return p.read_bytes(), ctype

        def _resolve(self, path: str) -> Path | None:
            rel = posixpath.normpath(urllib.parse.unquote(path)).lstrip("/")
            if rel in (".", ""):
                rel = ""
            p = (root / rel).resolve()
            if p != root and root not in p.parents:
                return None
            return p

        def do_HEAD(self):
            self.do_GET(head=True)

        def do_GET(self, head: bool = False):
            path = urllib.parse.urlsplit(self.path).path
            p = self._resolve(path)
            if p is not None:
                if path.endswith("/") and (p / "index.html").is_file():
                    return self._send(200, *self._file(p / "index.html"), head=head)
                if p.is_file() and not path.endswith("/"):
                    # c2o site push stores the worked example's files with this header
                    extra = {"Content-Disposition": "attachment"} if path.startswith("/data/") else None
                    return self._send(200, *self._file(p), extra, head=head)
                if p.is_dir() and (p / "index.html").is_file():
                    return self._send(301, b"", "text/plain", {"Location": path + "/"}, head=head)
            nf = root / "404.html"
            body = nf.read_bytes() if nf.is_file() else b"not found"
            return self._send(404, body, "text/html; charset=utf-8", head=head)

        def _refuse(self):
            self._send(405, b"", "text/plain")

        do_POST = do_PUT = do_DELETE = do_PATCH = _refuse

    return H


def serve(root: Path, port: int = 0, host: str = "127.0.0.1") -> tuple[ThreadingHTTPServer, threading.Thread]:
    """Start in a thread; returns (server, thread). ``server.server_address[1]`` is the port."""
    srv = ThreadingHTTPServer((host, port), make_handler(root))
    th = threading.Thread(target=srv.serve_forever, daemon=True)
    th.start()
    return srv, th


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("root", type=Path, nargs="?", default=HERE / "out")
    ap.add_argument("--port", type=int, default=8085)
    ap.add_argument("--host", default="127.0.0.1")
    a = ap.parse_args()
    srv = ThreadingHTTPServer((a.host, a.port), make_handler(a.root))
    print(f"public site from {a.root} on http://{a.host}:{a.port}/  (Ctrl+C to stop)")
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
