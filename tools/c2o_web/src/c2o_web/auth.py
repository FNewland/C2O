"""Who is asking: the IAP identity on c2o.live, a browser cookie on a laptop.

``iap``         verify IAP's signed header ``X-Goog-IAP-JWT-Assertion`` (ES256,
                Google's keys from ``www.gstatic.com/iap/verify/public_key-jwk``,
                cached 12 h), audience one of ``C2O_WEB_IAP_AUDIENCES`` (the
                ``tools`` backend service, written by setup.sh), issuer
                ``https://cloud.google.com/iap``; the person is the ``email``
                claim. Needs PyJWT with cryptography (``pip install c2o-web[iap]``).
``iap-header``  trust ``X-Goog-Authenticated-User-Email`` (escape hatch; the VPC
                firewall admits only the load balancer, but the header is not
                signed). Logged as unverified.
``local``       no sign-in: a random id in the cookie ``c2o_lb`` (the cookie the
                SMO screens' logbook uses on a laptop), shown as "this browser".

An instructor is an e-mail in ``C2O_WEB_INSTRUCTORS`` (or ``SMO_INSTRUCTORS``
from ground.env). Instructors see usage counts, never anyone's case text.
"""
from __future__ import annotations

import logging
import re
import secrets
import time
from dataclasses import dataclass

from .config import Config

log = logging.getLogger("c2o_web.auth")

JWT_HEADER = "X-Goog-IAP-JWT-Assertion"
EMAIL_HEADER = "X-Goog-Authenticated-User-Email"
KEYS_URL = "https://www.gstatic.com/iap/verify/public_key-jwk"
ISSUER = "https://cloud.google.com/iap"
COOKIE = "c2o_lb"
_COOKIE_RE = re.compile(r"^local:[0-9a-f]{32}$")
_EMAIL_RE = re.compile(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+$")


@dataclass(frozen=True)
class Person:
    id: str                    # e-mail (lower case) or local:<hex>
    email: str | None
    instructor: bool
    verified: bool

    @property
    def local(self) -> bool:
        return self.email is None


class AuthError(Exception):
    def __init__(self, key: str):
        super().__init__(key)
        self.key = key


class Identity:
    def __init__(self, cfg: Config):
        self.cfg = cfg
        self._keys: dict | None = cfg.iap_keys
        self._keys_at = time.time() if cfg.iap_keys else 0.0
        self._last_fetch_try = 0.0

    def _person(self, email: str, verified: bool) -> Person:
        email = email.strip().lower()
        if not _EMAIL_RE.match(email):
            raise AuthError("auth.bad_identity")
        return Person(email, email, email in self.cfg.instructors, verified)

    async def _jwks(self, force: bool = False) -> dict | None:
        fresh = self._keys is not None and time.time() - self._keys_at < 12 * 3600
        if self.cfg.iap_keys is not None:
            return self.cfg.iap_keys
        if fresh and not force:
            return self._keys
        if time.time() - self._last_fetch_try < 60 and self._keys is not None:
            return self._keys
        self._last_fetch_try = time.time()
        try:
            import aiohttp
            async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=10)) as s:
                async with s.get(KEYS_URL) as r:
                    r.raise_for_status()
                    self._keys = await r.json(content_type=None)
                    self._keys_at = time.time()
        except Exception as exc:  # noqa: BLE001
            log.warning("could not fetch the IAP keys: %s", exc)
        return self._keys

    async def _verify(self, token: str) -> str:
        try:
            import jwt
        except ImportError as exc:  # pragma: no cover
            raise AuthError("auth.no_jwt") from exc
        if not self.cfg.iap_audiences:
            raise AuthError("auth.audience_unset")
        try:
            kid = jwt.get_unverified_header(token).get("kid")
        except jwt.PyJWTError as exc:
            raise AuthError("auth.bad_token") from exc
        keys = await self._jwks()
        key = None
        for attempt in (0, 1):
            if keys:
                for k in keys.get("keys", []):
                    if k.get("kid") == kid:
                        key = jwt.PyJWK.from_dict(k, algorithm="ES256").key
            if key is not None or attempt:
                break
            keys = await self._jwks(force=True)
        if key is None:
            raise AuthError("auth.bad_token")
        try:
            claims = jwt.decode(token, key=key, algorithms=["ES256"], audience=list(self.cfg.iap_audiences),
                                issuer=ISSUER, leeway=30, options={"require": ["exp", "iat", "aud", "iss"]})
        except jwt.PyJWTError as exc:
            raise AuthError("auth.bad_token") from exc
        email = claims.get("email")
        if not isinstance(email, str):
            raise AuthError("auth.bad_identity")
        return email

    async def identify(self, request) -> tuple[Person, str | None]:
        """(person, cookie value to set or None). Raises AuthError."""
        mode = self.cfg.auth
        if mode == "iap":
            token = request.headers.get(JWT_HEADER)
            if not token:
                raise AuthError("auth.no_token")
            return self._person(await self._verify(token), True), None
        if mode == "iap-header":
            raw = request.headers.get(EMAIL_HEADER, "")
            email = raw.split(":", 1)[1] if ":" in raw else raw
            if not email.strip():
                raise AuthError("auth.no_token")
            return self._person(email, False), None
        cookie = request.cookies.get(COOKIE, "")
        new = None
        if not _COOKIE_RE.match(cookie):
            cookie = new = "local:" + secrets.token_hex(16)
        return Person(cookie, None, self.cfg.local_instructor, False), new
