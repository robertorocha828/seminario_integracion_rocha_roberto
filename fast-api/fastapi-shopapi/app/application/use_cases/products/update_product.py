# app/application/use_cases/products/update_product.py
from typing import Any

from app.application.use_cases.products.common import to_view, validar_precio_stock
from app.application.use_cases.products.dtos import ProductView
from app.domain.entities.uploaded_file import UploadedFile
from app.domain.exceptions import FieldValidationError, NotFoundError
from app.domain.repositories.product_repository import ProductRepository
from app.domain.services.image_storage import ImageStorage


class UpdateProductUseCase:
    """PATCH — admite cambios de campos (ya tipados por el controller, venga
    la petición en JSON o en multipart/form-data) y, opcionalmente, una
    imagen nueva."""

    def __init__(self, products: ProductRepository, images: ImageStorage) -> None:
        self.products = products
        self.images = images

    def execute(
        self,
        product_id: int,
        changes: dict[str, Any],
        image: UploadedFile | None = None,
    ) -> ProductView:
        producto = self.products.get_by_id(product_id)
        if producto is None:
            raise NotFoundError("Not Found")

        for campo, valor in changes.items():
            setattr(producto, campo, valor)

        if image is not None:
            error = self.images.validate(image)
            if error:
                raise FieldValidationError({"image": [error]})
            producto.image = self.images.save(image, subdir="products")

        validar_precio_stock(producto.price, producto.stock)

        actualizado = self.products.update(producto)
        return to_view(actualizado, self.products)