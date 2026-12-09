"""Security hardening: response headers, CSRF-style origin checks, rate limiting, request IDs, logging."""
import logging
import threading
import time
import uuid
from collections import defaultdict, deque

from flask import Response, g, jsonify, request

log = logging.getLogger("glucocare")

CSP = ("default-src 'self'; script-src 'self'; style-src 'self'; img-src 'self' data:; font-src 'self'; "
       "connect-src 'self'; object-src 'none'; base-uri 'none'; form-action 'self'; frame-ancestors 'none'")


class RateLimiter:
    """Small thread-safe sliding-window limiter, kept in memory.

    Per process: with N gunicorn workers the effective limit is up to N x the configured value.
    For exact limits across workers put a reverse proxy / Redis-backed limiter in front.
    """

    def __init__(self, max_keys: int = 10_000):
        self._hits = defaultdict(deque)
        self._lock = threading.Lock()
        self._max_keys = max_keys

    def check(self, key: str, limit: int, window: float = 60.0):
        """Return (allowed, retry_after_seconds)."""
        now = time.monotonic()
        with self._lock:
            if len(self._hits) > self._max_keys:                     # bound memory
                for k in [k for k, q in self._hits.items() if not q or now - q[-1] > window]:
                    del self._hits[k]
            q = self._hits[key]
            while q and now - q[0] > window:
                q.popleft()
            if len(q) >= limit:
                return False, max(1, int(window - (now - q[0])) + 1)
            q.append(now)
            return True, 0


def error_response(code: str, status: int, retry_after: int = 0):
    body = {"error": {"code": code}}
    resp = jsonify(body)
    resp.status_code = status
    if retry_after:
        resp.headers["Retry-After"] = str(retry_after)
    return resp


def init_security(app):
    limiter = RateLimiter()
    app.extensions["limiter"] = limiter

    @app.before_request
    def _guard():
        g.request_id = request.headers.get("X-Request-ID", "")[:64] or uuid.uuid4().hex[:16]
        g.t0 = time.perf_counter()
        if not request.path.startswith("/api/"):
            return None
        if request.method == "POST":
            # Browsers cannot send cross-site JSON without a CORS preflight, which we never grant.
            if request.mimetype != "application/json":
                return error_response("unsupported_media_type", 415)
            origin = request.headers.get("Origin")
            if origin and origin.rstrip("/") != request.host_url.rstrip("/"):
                return error_response("bad_origin", 403)
        limit = (app.config["RATE_LIMIT_START_PER_MIN"] if request.path == "/api/start"
                 else app.config["RATE_LIMIT_PER_MIN"])
        ok, retry = limiter.check(f"{request.remote_addr}|{request.path}", limit)
        if not ok:
            return error_response("rate_limited", 429, retry)
        return None

    @app.after_request
    def _headers(resp: Response):
        resp.headers["Content-Security-Policy"] = CSP
        resp.headers["X-Content-Type-Options"] = "nosniff"
        resp.headers["X-Frame-Options"] = "DENY"
        resp.headers["Referrer-Policy"] = "no-referrer"
        resp.headers["Permissions-Policy"] = "camera=(), microphone=(), geolocation=(), payment=()"
        resp.headers["Cross-Origin-Opener-Policy"] = "same-origin"
        resp.headers["Cross-Origin-Resource-Policy"] = "same-origin"
        if app.config.get("PRODUCTION"):
            resp.headers["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains"
        if request.path.startswith("/api/") or request.path in ("/health", "/ready"):
            resp.headers["Cache-Control"] = "no-store"
        rid = getattr(g, "request_id", "")
        if rid:
            resp.headers["X-Request-ID"] = rid
            # Metadata only: never log request bodies, answers or IP addresses.
            log.info("%s %s -> %s %.1fms rid=%s", request.method, request.path, resp.status_code,
                     (time.perf_counter() - g.t0) * 1000, rid)
        return resp

    @app.errorhandler(Exception)
    def _unhandled(exc):
        from werkzeug.exceptions import HTTPException
        if isinstance(exc, HTTPException):
            code = {400: "bad_request", 404: "not_found", 405: "method_not_allowed", 413: "payload_too_large",
                    415: "unsupported_media_type", 429: "rate_limited"}.get(exc.code, "http_error")
            if request.path.startswith("/api/"):
                return error_response(code, exc.code or 500)
            return exc
        log.exception("unhandled error rid=%s", getattr(g, "request_id", ""))
        if request.path.startswith("/api/"):
            return error_response("internal_error", 500)
        return Response("Internal server error", status=500, mimetype="text/plain")
