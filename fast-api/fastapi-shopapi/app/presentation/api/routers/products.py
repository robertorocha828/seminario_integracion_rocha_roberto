# app/presentation/api/routers/products.py
from decimal import Decimal, InvalidOperation

from fastapi import APIRouter, Depends, Request
from starlette.datastructures import UploadFile as StarletteUploadFile

from app.application.use_cases.products.create_product import CreateProductUseCase
from app.application.use_cases.products.delete_product import DeleteProductUseCase
from app.application.use_cases.products.get_product import GetProductUseCase
from app.application.use_cases.products.get_product_stats import GetProductStatsUseCase
from app.application.use_cases.products.list_products import (
    ListAvailableProductsUseCase,
    ListProductsUseCase,
)
from app.application.use_cases.products.replace_product import ReplaceProductUseCase
from app.application.use_cases.products.restock_product import RestockProductUseCase
from app.application.use_cases.products.update_product import UpdateProductUseCase
from app.domain.entities.uploaded_file import UploadedFile
from app.domain.entities.user import User
from app.domain.repositories.product_repository import ProductFilters
from app.presentation.api.dependencies import (
    get_create_product_use_case,
    get_current_user,
    get_delete_product_use_case,
    get_get_product_use_case,
    get_list_available_products_use_case,
    get_list_products_use_case,
    get_product_stats_use_case,
    get_replace_product_use_case,
    get_restock_product_use_case,
    get_update_product_use_case,
    require_staff_user,
    staff_write_or_read,
)
from app.presentation.api.mappers import product_view_to_out
from app.presentation.api.pagination import PageParams, paginated_response
from app.presentation.api.schemas.products import (
    ProductCreate,
    ProductOut,
    ProductPut,
    ProductStatsOut,
    ProductUpdate,
)

router = APIRouter(prefix="/products", tags=["products"])


@router.get("/available/")
def available_products(
    request: Request,
    params: PageParams = Depends(),
    use_case: ListAvailableProductsUseCase = Depends(get_list_available_products_use_case),
) -> dict:
    pagina = use_case.execute(params.page, params.page_size)
    return paginated_response(pagina, params, request, product_view_to_out)


@router.get("/stats/", response_model=ProductStatsOut)
def product_stats(
    _usuario: User = Depends(get_current_user),
    use_case: GetProductStatsUseCase = Depends(get_product_stats_use_case),
) -> ProductStatsOut:
    stats = use_case.execute()
    return ProductStatsOut(
        total_active=stats.total_active,
        total_inactive=stats.total_inactive,
        out_of_stock=stats.out_of_stock,
        avg_price=stats.avg_price,
        max_price=stats.max_price,
        min_price=stats.min_price,
        total_stock=stats.total_stock,
    )


@router.get("/")
def list_products(
    request: Request,
    params: PageParams = Depends(),
    name: str | None = None,
    price_min: Decimal | None = None,
    price_max: Decimal | None = None,
    stock_min: int | None = None,
    stock_max: int | None = None,
    category_name: str | None = None,
    is_active: bool | None = None,
    category: int | None = None,
    search: str | None = None,
    ordering: str | None = None,
    _usuario: User = Depends(staff_write_or_read),
    use_case: ListProductsUseCase = Depends(get_list_products_use_case),
) -> dict:
    filtros = ProductFilters(
        name=name,
        price_min=price_min,
        price_max=price_max,
        stock_min=stock_min,
        stock_max=stock_max,
        category_id=category,
        category_name=category_name,
        is_active=is_active,
        search=search,
        ordering=ordering,
    )
    pagina = use_case.execute(filtros, params.page, params.page_size)
    return paginated_response(pagina, params, request, product_view_to_out)


@router.post("/", response_model=ProductOut, status_code=201)
def create_product(
    payload: ProductCreate,
    _usuario: User = Depends(staff_write_or_read),
    use_case: CreateProductUseCase = Depends(get_create_product_use_case),
) -> ProductOut:
    vista = use_case.execute(
        payload.name, payload.description, payload.price, payload.stock, payload.is_active,
        payload.category_id,
    )
    return product_view_to_out(vista)


@router.get("/{product_id}/", response_model=ProductOut)
def get_product(
    product_id: int,
    _usuario: User = Depends(staff_write_or_read),
    use_case: GetProductUseCase = Depends(get_get_product_use_case),
) -> ProductOut:
    return product_view_to_out(use_case.execute(product_id))


@router.patch("/{product_id}/", response_model=ProductOut)
async def update_product(
    product_id: int,
    request: Request,
    _usuario: User = Depends(require_staff_user),
    use_case: UpdateProductUseCase = Depends(get_update_product_use_case),
) -> ProductOut:
    content_type = request.headers.get("content-type", "")
    changes: dict = {}
    image: UploadedFile | None = None

    if content_type.startswith("multipart/form-data"):
        form = await request.form()

        if form.get("name"):
            changes["name"] = form["name"]
        if form.get("description"):
            changes["description"] = form["description"]
        if form.get("price"):
            try:
                changes["price"] = Decimal(str(form["price"]))
            except InvalidOperation:
                pass
        if form.get("stock"):
            changes["stock"] = int(form["stock"])
        if form.get("is_active"):
            changes["is_active"] = str(form["is_active"]).lower() in ("true", "1")
        if form.get("category_id"):
            changes["category_id"] = int(form["category_id"])

        archivo = form.get("image")
        if isinstance(archivo, StarletteUploadFile):
            contenido = await archivo.read()
            image = UploadedFile(
                filename=archivo.filename or "",
                content_type=archivo.content_type or "",
                content=contenido,
            )
    else:
        body = await request.json()
        data = ProductUpdate(**body)
        changes = data.model_dump(exclude_unset=True)

    vista = use_case.execute(product_id, changes, image)
    return product_view_to_out(vista)


@router.post("/{product_id}/restock/")
def restock_product(
    product_id: int,
    payload: dict,
    _usuario: User = Depends(require_staff_user),
    use_case: RestockProductUseCase = Depends(get_restock_product_use_case),
) -> dict:
    product_id_result, name, new_stock = use_case.execute(product_id, payload.get("quantity", 0))
    return {"id": product_id_result, "name": name, "new_stock": new_stock}


@router.put("/{product_id}/", response_model=ProductOut)
def replace_product(
    product_id: int,
    payload: ProductPut,
    _usuario: User = Depends(staff_write_or_read),
    use_case: ReplaceProductUseCase = Depends(get_replace_product_use_case),
) -> ProductOut:
    vista = use_case.execute(
        product_id, payload.name, payload.description, payload.price, payload.stock,
        payload.is_active, payload.category_id,
    )
    return product_view_to_out(vista)


@router.delete("/{product_id}/", status_code=204)
def delete_product(
    product_id: int,
    _usuario: User = Depends(staff_write_or_read),
    use_case: DeleteProductUseCase = Depends(get_delete_product_use_case),
) -> None:
    use_case.execute(product_id)