"""Google OAuth/OIDC via a mocked provider (no network).

Exercises the provider-agnostic boundary + account linking + token issuance
without contacting Google.
"""

from __future__ import annotations

from app.core.oauth import AuthorizationRequest, OIDCIdentity, register_provider
from app.core.security import decode_access_token
from app.services import oauth as oauth_service


class _FakeProvider:
    name = "fake"

    def __init__(self, subject: str, email: str) -> None:
        self._identity = OIDCIdentity(
            provider=self.name, subject=subject, email=email, name="OAuth User"
        )

    def authorization_request(self, redirect_uri: str) -> AuthorizationRequest:
        return AuthorizationRequest(
            url="https://fake/authorize", state="state-abc", nonce="n", code_verifier="v"
        )

    async def exchange_code(
        self, *, code: str, code_verifier: str, redirect_uri: str, nonce: str
    ) -> OIDCIdentity:
        return self._identity


async def test_oauth_creates_then_links_same_user() -> None:
    register_provider(_FakeProvider(subject="sub-123", email="oauth-user@example.com"))

    # First login creates a new user + personal org.
    await oauth_service.begin_login("fake", "http://localhost:8000/cb")
    first = await oauth_service.complete_login("fake", code="c", state="state-abc")
    sub_first = decode_access_token(first.access_token)["sub"]

    # Second login with the same OIDC subject links to the SAME user.
    await oauth_service.begin_login("fake", "http://localhost:8000/cb")
    second = await oauth_service.complete_login("fake", code="c", state="state-abc")
    sub_second = decode_access_token(second.access_token)["sub"]

    assert sub_first == sub_second


async def test_oauth_invalid_state_rejected() -> None:
    register_provider(_FakeProvider(subject="sub-x", email="x@example.com"))
    import pytest

    from app.core.errors import UnauthorizedError

    with pytest.raises(UnauthorizedError):
        await oauth_service.complete_login("fake", code="c", state="does-not-exist")
