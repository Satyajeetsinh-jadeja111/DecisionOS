"""Provider-agnostic OIDC boundary (O-2, O-10, ADR-0017).

Google is the first concrete provider, but no Google-specific logic leaks outside
``GoogleOIDCProvider``. The rest of the app depends only on ``OIDCProvider`` and
``OIDCIdentity``. Adding another provider later = another adapter + registration.
"""

from __future__ import annotations

import secrets
from collections.abc import Callable
from dataclasses import dataclass
from typing import Any, Protocol
from urllib.parse import urlencode

import httpx
from authlib.jose import JsonWebKey, jwt

from app.core.config import get_settings


@dataclass(frozen=True)
class OIDCIdentity:
    """The validated result of an OIDC login."""

    provider: str
    subject: str
    email: str
    name: str


@dataclass(frozen=True)
class AuthorizationRequest:
    url: str
    state: str
    nonce: str
    code_verifier: str


def _pkce_pair() -> tuple[str, str]:
    import base64
    import hashlib

    verifier = secrets.token_urlsafe(64)
    challenge = (
        base64.urlsafe_b64encode(hashlib.sha256(verifier.encode()).digest()).decode().rstrip("=")
    )
    return verifier, challenge


class OIDCProvider(Protocol):
    name: str

    def authorization_request(self, redirect_uri: str) -> AuthorizationRequest: ...

    async def exchange_code(
        self, *, code: str, code_verifier: str, redirect_uri: str, nonce: str
    ) -> OIDCIdentity: ...


class GoogleOIDCProvider:
    """Google OIDC via discovery + PKCE + id_token (JWKS) validation."""

    name = "google"

    def __init__(self) -> None:
        settings = get_settings()
        if settings.google_client_id is None or settings.google_client_secret is None:
            raise ValueError("Google OAuth is not configured")
        self._client_id = settings.google_client_id
        self._client_secret = settings.google_client_secret.get_secret_value()
        self._discovery_url = settings.google_discovery_url

    async def _discovery(self) -> dict[str, str]:
        async with httpx.AsyncClient(timeout=10) as client:
            resp = await client.get(self._discovery_url)
            resp.raise_for_status()
            data: dict[str, str] = resp.json()
            return data

    def authorization_request(self, redirect_uri: str) -> AuthorizationRequest:
        state = secrets.token_urlsafe(24)
        nonce = secrets.token_urlsafe(24)
        verifier, challenge = _pkce_pair()
        # Authorization endpoint is discovered lazily at exchange time; for the redirect
        # we use Google's well-known endpoint via query params.
        params = {
            "client_id": self._client_id,
            "response_type": "code",
            "scope": "openid email profile",
            "redirect_uri": redirect_uri,
            "state": state,
            "nonce": nonce,
            "code_challenge": challenge,
            "code_challenge_method": "S256",
        }
        url = "https://accounts.google.com/o/oauth2/v2/auth?" + urlencode(params)
        return AuthorizationRequest(url=url, state=state, nonce=nonce, code_verifier=verifier)

    async def exchange_code(
        self, *, code: str, code_verifier: str, redirect_uri: str, nonce: str
    ) -> OIDCIdentity:
        discovery = await self._discovery()
        async with httpx.AsyncClient(timeout=10) as client:
            token_resp = await client.post(
                discovery["token_endpoint"],
                data={
                    "grant_type": "authorization_code",
                    "code": code,
                    "redirect_uri": redirect_uri,
                    "client_id": self._client_id,
                    "client_secret": self._client_secret,
                    "code_verifier": code_verifier,
                },
            )
            token_resp.raise_for_status()
            id_token = token_resp.json()["id_token"]
            jwks_resp = await client.get(discovery["jwks_uri"])
            jwks_resp.raise_for_status()
            import_key_set: Callable[[dict[str, Any]], Any] = JsonWebKey.import_key_set
            keys = import_key_set(jwks_resp.json())

        decode: Callable[[str, Any], Any] = jwt.decode
        claims = decode(id_token, keys)
        claims.validate()  # exp/iat/nbf
        if claims.get("iss") not in (discovery["issuer"],):
            raise ValueError("invalid issuer")
        if claims.get("aud") != self._client_id:
            raise ValueError("invalid audience")
        if claims.get("nonce") != nonce:
            raise ValueError("invalid nonce")
        return OIDCIdentity(
            provider=self.name,
            subject=str(claims["sub"]),
            email=str(claims.get("email", "")).lower(),
            name=str(claims.get("name", "")) or str(claims.get("email", "")),
        )


_PROVIDERS: dict[str, OIDCProvider] = {}


def register_provider(provider: OIDCProvider) -> None:
    _PROVIDERS[provider.name] = provider


def get_provider(name: str) -> OIDCProvider:
    if name not in _PROVIDERS:
        if name == "google":
            register_provider(GoogleOIDCProvider())
        else:
            raise KeyError(name)
    return _PROVIDERS[name]
