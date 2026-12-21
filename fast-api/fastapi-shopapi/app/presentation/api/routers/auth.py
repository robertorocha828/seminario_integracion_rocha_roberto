# app/presentation/api/routers/auth.py
from fastapi import APIRouter, Depends, status

from app.application.use_cases.auth.login import LoginUseCase
from app.application.use_cases.auth.register_user import RegisterUserUseCase
from app.presentation.api.dependencies import get_login_use_case, get_register_use_case
from app.presentation.api.schemas.auth import LoginIn, RegisterIn, TokenResponse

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