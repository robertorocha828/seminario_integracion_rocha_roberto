# app/presentation/api/routers/categories.py
from fastapi import APIRouter, Depends, Request

from app.application.use_cases.categories.create_category import CreateCategoryUseCase
from app.application.use_cases.categories.delete_category import DeleteCategoryUseCase
from app.application.use_cases.categories.get_category import GetCategoryUseCase
from app.application.use_cases.categories.get_category_stats import GetCategoryStatsUseCase
from app.application.use_cases.categories.list_categories import ListCategoriesUseCase
from app.application.use_cases.categories.list_category_products import (
    ListCategoryProductsUseCase,
)
from app.application.use_cases.categories.replace_category import ReplaceCategoryUseCase
from app.application.use_cases.categories.update_category import UpdateCategoryUseCase
from app.domain.entities.user import User
from app.domain.repositories.category_repository import CategoryFilters
from app.presentation.api.dependencies import (
    get_category_stats_use_case,
    get_create_category_use_case,
    get_delete_category_use_case,
    get_get_category_use_case,
    get_list_categories_use_case,
    get_list_category_products_use_case,
    get_replace_category_use_case,
    get_update_category_use_case,
    staff_write_or_read,
)
from app.presentation.api.mappers import category_view_to_out, product_to_summary_out
from app.presentation.api.pagination import PageParams, paginated_response
from app.presentation.api.schemas.categories import (
    CategoryCreate,
    CategoryOut,
    CategoryPut,
    CategoryStatsOut,
    CategoryUpdate,
)

router = APIRouter(prefix="/categories", tags=["categories"])


@router.get("/")
def list_categories(
    request: Request,
    params: PageParams = Depends(),
    name: str | None = None,
    is_active: bool | None = None,
    search: str | None = None,
    ordering: str | None = None,
    _usuario: User = Depends(staff_write_or_read),
    use_case: ListCategoriesUseCase = Depends(get_list_categories_use_case),
) -> dict:
    filtros = CategoryFilters(name=name, is_active=is_active, search=search, ordering=ordering)
    pagina = use_case.execute(filtros, params.page, params.page_size)
    return paginated_response(pagina, params, request, category_view_to_out)


@router.post("/", response_model=CategoryOut, status_code=201)
def create_category(
    payload: CategoryCreate,
    _usuario: User = Depends(staff_write_or_read),
    use_case: CreateCategoryUseCase = Depends(get_create_category_use_case),
) -> CategoryOut:
    vista = use_case.execute(payload.name, payload.slug, payload.description, payload.is_active)
    return category_view_to_out(vista)


@router.get("/stats/", response_model=CategoryStatsOut)
def category_stats(
    _usuario: User = Depends(staff_write_or_read),
    use_case: GetCategoryStatsUseCase = Depends(get_category_stats_use_case),
) -> CategoryStatsOut:
    stats = use_case.execute()
    return CategoryStatsOut(
        total=stats.total,
        active=stats.active,
        inactive=stats.inactive,
        detail=[
            {"id": d.id, "name": d.name, "num_products": d.num_products, "is_active": d.is_active}
            for d in stats.detail
        ],
    )


@router.get("/{category_id}/", response_model=CategoryOut)
def get_category(
    category_id: int,
    _usuario: User = Depends(staff_write_or_read),
    use_case: GetCategoryUseCase = Depends(get_get_category_use_case),
) -> CategoryOut:
    return category_view_to_out(use_case.execute(category_id))


@router.patch("/{category_id}/", response_model=CategoryOut)
def update_category(
    category_id: int,
    payload: CategoryUpdate,
    _usuario: User = Depends(staff_write_or_read),
    use_case: UpdateCategoryUseCase = Depends(get_update_category_use_case),
) -> CategoryOut:
    cambios = payload.model_dump(exclude_unset=True)
    return category_view_to_out(use_case.execute(category_id, cambios))


@router.put("/{category_id}/", response_model=CategoryOut)
def replace_category(
    category_id: int,
    payload: CategoryPut,
    _usuario: User = Depends(staff_write_or_read),
    use_case: ReplaceCategoryUseCase = Depends(get_replace_category_use_case),
) -> CategoryOut:
    vista = use_case.execute(
        category_id, payload.name, payload.slug, payload.description, payload.is_active
    )
    return category_view_to_out(vista)


@router.delete("/{category_id}/", status_code=204)
def delete_category(
    category_id: int,
    _usuario: User = Depends(staff_write_or_read),
    use_case: DeleteCategoryUseCase = Depends(get_delete_category_use_case),
) -> None:
    use_case.execute(category_id)


@router.get("/{category_id}/products/")
def category_products(
    category_id: int,
    request: Request,
    params: PageParams = Depends(),
    _usuario: User = Depends(staff_write_or_read),
    use_case: ListCategoryProductsUseCase = Depends(get_list_category_products_use_case),
) -> dict:
    pagina = use_case.execute(category_id, params.page, params.page_size)
    return paginated_response(pagina, params, request, product_to_summary_out)