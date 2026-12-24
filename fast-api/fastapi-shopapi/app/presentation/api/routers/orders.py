# app/presentation/api/routers/orders.py
from fastapi import APIRouter, Depends, status

from app.application.use_cases.orders.add_item import AddItemUseCase
from app.application.use_cases.orders.confirm_order import ConfirmOrderUseCase
from app.application.use_cases.orders.create_order import CreateOrderUseCase
from app.application.use_cases.orders.delete_order import DeleteOrderUseCase
from app.application.use_cases.orders.get_order import GetOrderUseCase
from app.domain.entities.user import User
from app.presentation.api.dependencies import (
    get_add_item_use_case,
    get_confirm_order_use_case,
    get_create_order_use_case,
    get_current_user,
    get_delete_order_use_case,
    get_get_order_use_case,
)
from app.presentation.api.mappers import order_to_out
from app.presentation.api.schemas.orders import AddItemIn, OrderOut

from datetime import date

from fastapi import APIRouter, Depends, Query, Request, status

from app.application.use_cases.orders.get_order_stats import GetOrderStatsUseCase
from app.application.use_cases.orders.list_orders import ListOrdersUseCase
from app.application.use_cases.orders.update_order_status import UpdateOrderStatusUseCase
from app.domain.repositories.order_repository import OrderFilters
from app.presentation.api.dependencies import (
    get_list_orders_use_case,
    get_order_stats_use_case,
    get_update_order_status_use_case,
    require_staff_user,
)
from app.presentation.api.pagination import PageParams, paginated_response
from app.presentation.api.schemas.orders import OrderStatsOut, UpdateStatusIn

router = APIRouter(prefix="/orders", tags=["orders"])


@router.get("/stats/", response_model=OrderStatsOut)
def order_stats(
    _staff: User = Depends(require_staff_user),
    use_case: GetOrderStatsUseCase = Depends(get_order_stats_use_case),
) -> OrderStatsOut:
    stats = use_case.execute()
    return OrderStatsOut(
        total_orders=stats.total_orders, total_revenue=stats.total_revenue, by_status=stats.by_status
    )


@router.get("/")
def list_orders(
    request: Request,
    params: PageParams = Depends(),
    status_: str | None = Query(None, alias="status"),
    from_date: date | None = None,
    to_date: date | None = None,
    ordering: str | None = None,
    current_user: User = Depends(get_current_user),
    use_case: ListOrdersUseCase = Depends(get_list_orders_use_case),
) -> dict:
    filtros = OrderFilters(status=status_, from_date=from_date, to_date=to_date, ordering=ordering)
    pagina = use_case.execute(current_user, filtros, params.page, params.page_size)
    return paginated_response(pagina, params, request, order_to_out)


@router.post("/{order_id}/update-status/", response_model=OrderOut)
def update_status(
    order_id: int,
    data: UpdateStatusIn,
    _staff: User = Depends(require_staff_user),
    use_case: UpdateOrderStatusUseCase = Depends(get_update_order_status_use_case),
) -> OrderOut:
    return order_to_out(use_case.execute(order_id, data.status))


@router.post("/", response_model=OrderOut, status_code=status.HTTP_201_CREATED)
def create_order(
    current_user: User = Depends(get_current_user),
    use_case: CreateOrderUseCase = Depends(get_create_order_use_case),
) -> OrderOut:
    return order_to_out(use_case.execute(current_user.id))


@router.get("/{order_id}/", response_model=OrderOut)
def get_order(
    order_id: int,
    current_user: User = Depends(get_current_user),
    use_case: GetOrderUseCase = Depends(get_get_order_use_case),
) -> OrderOut:
    return order_to_out(use_case.execute(order_id, current_user))


@router.delete("/{order_id}/", status_code=status.HTTP_204_NO_CONTENT)
def delete_order(
    order_id: int,
    current_user: User = Depends(get_current_user),
    use_case: DeleteOrderUseCase = Depends(get_delete_order_use_case),
) -> None:
    use_case.execute(order_id, current_user)


@router.post("/{order_id}/add-item/", response_model=OrderOut)
def add_item(
    order_id: int,
    data: AddItemIn,
    current_user: User = Depends(get_current_user),
    use_case: AddItemUseCase = Depends(get_add_item_use_case),
) -> OrderOut:
    return order_to_out(use_case.execute(order_id, current_user, data.product_id, data.quantity))


@router.post("/{order_id}/confirm/", response_model=OrderOut)
def confirm_order(
    order_id: int,
    current_user: User = Depends(get_current_user),
    use_case: ConfirmOrderUseCase = Depends(get_confirm_order_use_case),
) -> OrderOut:
    return order_to_out(use_case.execute(order_id, current_user))