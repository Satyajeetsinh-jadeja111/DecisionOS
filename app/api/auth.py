"""Auth + OAuth routers."""

from __future__ import annotations

from fastapi import APIRouter, Depends, Request, Response
from fastapi.responses import RedirectResponse

from app.api.deps import client_ip, csrf_protect, get_refresh_cookie, rate_limit_auth
from app.core.config import get_settings
from app.core.security import generate_csrf_token
from app.schemas.auth import LoginRequest, SignupRequest, TokenResponse
from app.services import auth as auth_service
from app.services import oauth as oauth_service
from app.services.auth import IssuedTokens

router = APIRouter(prefix="/auth", tags=["auth"])


def _set_auth_cookies(response: Response, tokens: IssuedTokens) -> None:
    settings = get_settings()
    response.set_cookie(
        settings.refresh_cookie_name,
        tokens.refresh_token,
        httponly=True,
        secure=settings.cookie_secure,
        samesite=settings.cookie_samesite,  # type: ignore[arg-type]
        max_age=settings.refresh_token_ttl_seconds,
        domain=settings.cookie_domain,
        path="/v1/auth",
    )
    response.set_cookie(
        settings.csrf_cookie_name,
        generate_csrf_token(),
        httponly=False,  # readable by JS so it can echo it in the X-CSRF-Token header
        secure=settings.cookie_secure,
        samesite=settings.cookie_samesite,  # type: ignore[arg-type]
        max_age=settings.refresh_token_ttl_seconds,
        domain=settings.cookie_domain,
        path="/",
    )


def _clear_auth_cookies(response: Response) -> None:
    settings = get_settings()
    response.delete_cookie(settings.refresh_cookie_name, path="/v1/auth")
    response.delete_cookie(settings.csrf_cookie_name, path="/")


def _token_response(tokens: IssuedTokens) -> TokenResponse:
    return TokenResponse(access_token=tokens.access_token, expires_in=tokens.expires_in)


@router.post("/signup", response_model=TokenResponse, dependencies=[Depends(rate_limit_auth)])
async def signup(body: SignupRequest, request: Request, response: Response) -> TokenResponse:
    ip = client_ip(request)
    tokens = await auth_service.signup(
        email=body.email, password=body.password, name=body.name, org_name=body.org_name, ip=ip
    )
    _set_auth_cookies(response, tokens)
    return _token_response(tokens)


@router.post("/login", response_model=TokenResponse, dependencies=[Depends(rate_limit_auth)])
async def login(body: LoginRequest, request: Request, response: Response) -> TokenResponse:
    ip = client_ip(request)
    ua = request.headers.get("User-Agent")
    tokens = await auth_service.login(
        email=body.email, password=body.password, ip=ip, user_agent=ua
    )
    _set_auth_cookies(response, tokens)
    return _token_response(tokens)


@router.post(
    "/refresh",
    response_model=TokenResponse,
    dependencies=[Depends(rate_limit_auth), Depends(csrf_protect)],
)
async def refresh(request: Request, response: Response) -> TokenResponse:
    ip = client_ip(request)
    ua = request.headers.get("User-Agent")
    tokens = await auth_service.refresh(
        raw_refresh=get_refresh_cookie(request), ip=ip, user_agent=ua
    )
    _set_auth_cookies(response, tokens)
    return _token_response(tokens)


@router.post("/logout", status_code=204, dependencies=[Depends(csrf_protect)])
async def logout(request: Request, response: Response) -> Response:
    await auth_service.logout(raw_refresh=get_refresh_cookie(request))
    _clear_auth_cookies(response)
    response.status_code = 204
    return response


@router.get("/oauth/{provider}", dependencies=[Depends(rate_limit_auth)])
async def oauth_start(provider: str) -> RedirectResponse:
    settings = get_settings()
    redirect_uri = f"{settings.oauth_redirect_base_url}/v1/auth/oauth/{provider}/callback"
    url = await oauth_service.begin_login(provider, redirect_uri)
    return RedirectResponse(url, status_code=302)


@router.get("/oauth/{provider}/callback", response_model=TokenResponse)
async def oauth_callback(
    provider: str, code: str, state: str, request: Request, response: Response
) -> TokenResponse:
    ip = client_ip(request)
    tokens = await oauth_service.complete_login(provider, code=code, state=state, ip=ip)
    _set_auth_cookies(response, tokens)
    return _token_response(tokens)
