# app/presentation/api/routers/users.py
from fastapi import APIRouter, Depends, Request
from starlette.datastructures import UploadFile as StarletteUploadFile

from app.application.use_cases.users.change_password import ChangePasswordUseCase
from app.application.use_cases.users.get_profile import GetProfileUseCase
from app.application.use_cases.users.update_profile import UpdateProfileUseCase
from app.domain.entities.uploaded_file import UploadedFile
from app.domain.entities.user import User
from app.presentation.api.dependencies import (
    get_change_password_use_case,
    get_current_user,
    get_profile_use_case,
    get_update_profile_use_case,
)
from app.presentation.api.mappers import user_view_to_profile_out
from app.presentation.api.schemas.users import ChangePasswordIn, UserProfileOut, UserProfileUpdate

from app.application.use_cases.users.create_user import CreateUserUseCase
from app.application.use_cases.users.delete_user import DeleteUserUseCase
from app.application.use_cases.users.get_user import GetUserUseCase
from app.application.use_cases.users.get_user_stats import GetUserStatsUseCase
from app.application.use_cases.users.list_users import ListUsersUseCase
from app.application.use_cases.users.replace_user import ReplaceUserUseCase
from app.application.use_cases.users.toggle_user_active import ToggleUserActiveUseCase
from app.application.use_cases.users.update_user import UpdateUserUseCase
from app.domain.repositories.user_repository import UserFilters
from app.presentation.api.dependencies import (
    get_create_user_use_case,
    get_delete_user_use_case,
    get_get_user_use_case,
    get_list_users_use_case,
    get_replace_user_use_case,
    get_toggle_user_active_use_case,
    get_update_user_use_case,
    get_user_stats_use_case,
    require_staff_user,
)
from app.presentation.api.mappers import user_view_to_admin_out
from app.presentation.api.pagination import PageParams, paginated_response
from app.presentation.api.schemas.users import (
    UserAdminCreate,
    UserAdminOut,
    UserAdminPut,
    UserAdminUpdate,
    UserStatsOut,
)

router = APIRouter(prefix="/users", tags=["users"])


@router.get("/profile/", response_model=UserProfileOut)
def get_profile(
    usuario: User = Depends(get_current_user),
    use_case: GetProfileUseCase = Depends(get_profile_use_case),
) -> UserProfileOut:
    return user_view_to_profile_out(use_case.execute(usuario))


@router.patch("/profile/", response_model=UserProfileOut)
async def update_profile(
    request: Request,
    usuario: User = Depends(get_current_user),
    use_case: UpdateProfileUseCase = Depends(get_update_profile_use_case),
) -> UserProfileOut:
    content_type = request.headers.get("content-type", "")
    changes: dict = {}
    avatar: UploadedFile | None = None

    if content_type.startswith("multipart/form-data"):
        form = await request.form()
        if form.get("email"):
            changes["email"] = form["email"]
        if form.get("first_name"):
            changes["first_name"] = form["first_name"]
        if form.get("last_name"):
            changes["last_name"] = form["last_name"]

        archivo = form.get("avatar")
        if isinstance(archivo, StarletteUploadFile):
            contenido = await archivo.read()
            avatar = UploadedFile(
                filename=archivo.filename or "",
                content_type=archivo.content_type or "",
                content=contenido,
            )
    else:
        body = await request.json()
        data = UserProfileUpdate(**body)
        changes = data.model_dump(exclude_unset=True)

    vista = use_case.execute(usuario, changes, avatar)
    return user_view_to_profile_out(vista)


@router.post("/change-password/", response_model=None)
def change_password(
    payload: ChangePasswordIn,
    usuario: User = Depends(get_current_user),
    use_case: ChangePasswordUseCase = Depends(get_change_password_use_case),
) -> dict:
    mensaje = use_case.execute(
        usuario, payload.current_password, payload.new_password, payload.new_password2
    )
    return {"message": mensaje}


@router.get("/stats/", response_model=UserStatsOut)
def user_stats(
    _staff: User = Depends(require_staff_user),
    use_case: GetUserStatsUseCase = Depends(get_user_stats_use_case),
) -> UserStatsOut:
    stats = use_case.execute()
    return UserStatsOut(
        total=stats.total, active=stats.active, inactive=stats.inactive, staff=stats.staff
    )


@router.get("/")
def list_users(
    request: Request,
    params: PageParams = Depends(),
    is_staff: bool | None = None,
    is_active: bool | None = None,
    search: str | None = None,
    ordering: str | None = None,
    _staff: User = Depends(require_staff_user),
    use_case: ListUsersUseCase = Depends(get_list_users_use_case),
) -> dict:
    filtros = UserFilters(search=search, is_staff=is_staff, is_active=is_active, ordering=ordering)
    pagina = use_case.execute(filtros, params.page, params.page_size)
    return paginated_response(pagina, params, request, user_view_to_admin_out)


@router.post("/", response_model=UserAdminOut, status_code=201)
def create_user(
    payload: UserAdminCreate,
    _staff: User = Depends(require_staff_user),
    use_case: CreateUserUseCase = Depends(get_create_user_use_case),
) -> UserAdminOut:
    vista = use_case.execute(
        payload.username, payload.email, payload.password, payload.first_name,
        payload.last_name, payload.is_staff, payload.is_active,
    )
    return user_view_to_admin_out(vista)


@router.get("/{user_id}/", response_model=UserAdminOut)
def get_user(
    user_id: int,
    _staff: User = Depends(require_staff_user),
    use_case: GetUserUseCase = Depends(get_get_user_use_case),
) -> UserAdminOut:
    return user_view_to_admin_out(use_case.execute(user_id))


@router.patch("/{user_id}/", response_model=UserAdminOut)
def update_user(
    user_id: int,
    payload: UserAdminUpdate,
    _staff: User = Depends(require_staff_user),
    use_case: UpdateUserUseCase = Depends(get_update_user_use_case),
) -> UserAdminOut:
    cambios = payload.model_dump(exclude_unset=True)
    return user_view_to_admin_out(use_case.execute(user_id, cambios))


@router.put("/{user_id}/", response_model=UserAdminOut)
def replace_user(
    user_id: int,
    payload: UserAdminPut,
    _staff: User = Depends(require_staff_user),
    use_case: ReplaceUserUseCase = Depends(get_replace_user_use_case),
) -> UserAdminOut:
    vista = use_case.execute(
        user_id, payload.email, payload.first_name, payload.last_name,
        payload.is_staff, payload.is_active,
    )
    return user_view_to_admin_out(vista)


@router.delete("/{user_id}/", status_code=204)
def delete_user(
    user_id: int,
    _staff: User = Depends(require_staff_user),
    use_case: DeleteUserUseCase = Depends(get_delete_user_use_case),
) -> None:
    use_case.execute(user_id)


@router.post("/{user_id}/toggle-active/")
def toggle_active(
    user_id: int,
    _staff: User = Depends(require_staff_user),
    use_case: ToggleUserActiveUseCase = Depends(get_toggle_user_active_use_case),
) -> dict:
    mensaje, is_active = use_case.execute(user_id)
    return {"message": mensaje, "is_active": is_active}