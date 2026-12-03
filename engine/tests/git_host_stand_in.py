"""A stand-in code host on the test machine, for the sign-ins the refresh scripts send (SLICE-032, ADR-0004).

`GitHostStandIn` serves a sandbox's bare `origin.git` over HTTP on `127.0.0.1` through `git http-backend`,
and records every `Authorization` header each request carried. With `require_sign_in=True` it answers 401
to a request that carries none. Nothing leaves the test machine.
"""

from __future__ import annotations

import subprocess
import threading
from dataclasses import dataclass
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Any
from urllib.parse import unquote, urlsplit

from git_sandbox import Sandbox

HOST = "127.0.0.1"
OK = 200
UNAUTHORIZED = 401
BAD_GATEWAY = 502


@dataclass(frozen=True)
class RecordedRequest:
    """One request the stand-in received and every `Authorization` header it carried."""

    method: str
    path: str
    authorization: list[str]


def serve_origin_of(sandbox: Sandbox, *, require_sign_in: bool = False) -> GitHostStandIn:
    """Start a `GitHostStandIn` for `sandbox` and point the `work` checkout's `origin` at it.

    The caller stops the host.
    """
    host = GitHostStandIn(sandbox, require_sign_in=require_sign_in)
    host.start()
    sandbox.git("remote", "set-url", "origin", host.url)
    return host


class GitHostStandIn:
    """Serves `sandbox.origin` as `http://127.0.0.1:<port>/origin.git` and records each request."""

    def __init__(self, sandbox: Sandbox, *, require_sign_in: bool = False) -> None:
        self.requests: list[RecordedRequest] = []
        self._origin = sandbox.origin
        self._env = dict(sandbox.env)
        self._require_sign_in = require_sign_in
        sandbox.git("config", "http.receivepack", "true", cwd=sandbox.origin)
        self._server = ThreadingHTTPServer((HOST, 0), self._handler())
        self._thread = threading.Thread(target=self._server.serve_forever, daemon=True)

    @property
    def url(self) -> str:
        """The address of the served repository."""
        return f"http://{HOST}:{self._server.server_address[1]}/{self._origin.name}"

    def start(self) -> None:
        self._thread.start()

    def stop(self) -> None:
        self._server.shutdown()
        self._server.server_close()
        self._thread.join()

    def _handler(self) -> type[BaseHTTPRequestHandler]:
        host = self

        class Handler(BaseHTTPRequestHandler):
            def do_GET(self) -> None:
                host._serve(self)

            def do_POST(self) -> None:
                host._serve(self)

            def log_message(self, format: str, *args: Any) -> None:
                return None

        return Handler

    def _serve(self, handler: BaseHTTPRequestHandler) -> None:
        length = int(handler.headers.get("Content-Length") or 0)
        body = handler.rfile.read(length)
        url = urlsplit(handler.path)
        sign_ins = handler.headers.get_all("Authorization", [])
        self.requests.append(RecordedRequest(handler.command, url.path, sign_ins))
        if self._require_sign_in and not sign_ins:
            handler.send_response(UNAUTHORIZED)
            handler.send_header("WWW-Authenticate", 'Basic realm="stand-in"')
            handler.send_header("Content-Length", "0")
            handler.end_headers()
            return
        status, headers, payload = self._backend(handler, url.path, url.query, body)
        handler.send_response(status)
        for name, value in headers:
            handler.send_header(name, value)
        handler.send_header("Content-Length", str(len(payload)))
        handler.end_headers()
        handler.wfile.write(payload)

    def _backend(
        self, handler: BaseHTTPRequestHandler, path: str, query: str, body: bytes
    ) -> tuple[int, list[tuple[str, str]], bytes]:
        """Run `git http-backend` as CGI for one request: the status, the headers and the body."""
        env = {
            **self._env,
            "GIT_PROJECT_ROOT": str(self._origin.parent),
            "GIT_HTTP_EXPORT_ALL": "1",
            "PATH_INFO": unquote(path),
            "QUERY_STRING": query,
            "REQUEST_METHOD": handler.command,
            "CONTENT_LENGTH": str(len(body)),
        }
        for header, variable in (
            ("Content-Type", "CONTENT_TYPE"),
            ("Git-Protocol", "HTTP_GIT_PROTOCOL"),
            ("Content-Encoding", "HTTP_CONTENT_ENCODING"),
        ):
            if handler.headers.get(header) is not None:
                env[variable] = handler.headers[header] or ""
        result = subprocess.run(
            ["git", "http-backend"],  # noqa: S607
            input=body,
            env=env,
            capture_output=True,
            check=False,
        )
        head, separator, payload = result.stdout.partition(b"\r\n\r\n")
        if not separator:
            return BAD_GATEWAY, [], result.stderr
        status = OK
        headers: list[tuple[str, str]] = []
        for line in head.decode("latin-1").split("\r\n"):
            name, _, value = line.partition(":")
            if name.lower() == "status":
                status = int(value.split()[0])
            else:
                headers.append((name, value.strip()))
        return status, headers, payload
