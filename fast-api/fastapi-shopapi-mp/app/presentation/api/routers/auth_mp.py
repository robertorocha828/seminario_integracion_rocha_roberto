from fastapi import APIRouter, Depends, status

from app.application.use_cases.auth.confirm_password_reset_mp import ConfirmPasswordResetUseCase
from app.application.use_cases.auth.login_mp import LoginUseCase
from app.application.use_cases.auth.logout_mp import LogoutUseCase
from app.application.use_cases.auth.refresh_token_mp import RefreshTokenUseCase
from app.application.use_cases.auth.register_user_mp import RegisterUserUseCase
from app.application.use_cases.auth.request_password_reset_mp import RequestPasswordResetUseCase
from app.application.use_cases.auth.verify_token_mp import VerifyTokenUseCase
from app.domain.entities.user_mp import User
from app.presentation.api.dependencies_mp import (
    get_confirm_password_reset_use_case,
    get_current_user,
    get_login_use_case,
    get_logout_use_case,
    get_refresh_token_use_case,
    get_register_use_case,
    get_request_password_reset_use_case,
    get_verify_token_use_case,
)
from app.presentation.api.schemas.auth_mp import (
    LoginIn,
    LogoutIn,
    RegisterIn,
    TokenRefreshIn,
    TokenRefreshOut,
    TokenResponse,
    TokenVerifyIn,
)
from app.presentation.api.schemas.password_reset_mp import (
    PasswordResetConfirmIn,
    PasswordResetRequestIn,
)
from app.presentation.api.schemas.user_mp import AspiranteOut

router = APIRouter(prefix="/auth", tags=["auth"])


def _to_token_response(resultado) -> TokenResponse:
    return TokenResponse(
        access=resultado.access,
        refresh=resultado.refresh,
        user_id=resultado.user.id,
        username=resultado.user.username,
        email=resultado.user.email,
        is_staff=resultado.user.is_staff,
    )


@router.post("/register/", response_model=TokenResponse, status_code=status.HTTP_201_CREATED)
def register(
    payload: RegisterIn,
    use_case: RegisterUserUseCase = Depends(get_register_use_case),
) -> TokenResponse:
    resultado = use_case.execute(payload.username, payload.email, payload.password, payload.password2)
    return _to_token_response(resultado)


@router.post("/login/", response_model=TokenResponse)
def login(
    payload: LoginIn,
    use_case: LoginUseCase = Depends(get_login_use_case),
) -> TokenResponse:
    resultado = use_case.execute(payload.username, payload.password)
    return _to_token_response(resultado)


@router.get("/me/", response_model=AspiranteOut)
def me(usuario: User = Depends(get_current_user)) -> User:
    return usuario


@router.post("/token/refresh/", response_model=TokenRefreshOut)
def refresh_token(
    payload: TokenRefreshIn,
    use_case: RefreshTokenUseCase = Depends(get_refresh_token_use_case),
) -> TokenRefreshOut:
    resultado = use_case.execute(payload.refresh)
    return TokenRefreshOut(access=resultado.access, refresh=resultado.refresh)


@router.post("/token/verify/", status_code=status.HTTP_200_OK)
def verify_token(
    payload: TokenVerifyIn,
    use_case: VerifyTokenUseCase = Depends(get_verify_token_use_case),
) -> dict:
    use_case.execute(payload.token)
    return {}


@router.post("/logout/", response_model=None)
def logout(
    payload: LogoutIn,
    usuario: User = Depends(get_current_user),
    use_case: LogoutUseCase = Depends(get_logout_use_case),
) -> dict:
    mensaje = use_case.execute(payload.refresh)
    return {"message": mensaje}


@router.post("/password-reset/")
def request_password_reset(
    payload: PasswordResetRequestIn,
    use_case: RequestPasswordResetUseCase = Depends(get_request_password_reset_use_case),
) -> dict:
    return use_case.execute(payload.email)


@router.post("/password-reset/confirm/")
def confirm_password_reset(
    payload: PasswordResetConfirmIn,
    use_case: ConfirmPasswordResetUseCase = Depends(get_confirm_password_reset_use_case),
) -> dict:
    return use_case.execute(payload.uid, payload.token, payload.new_password, payload.new_password2)