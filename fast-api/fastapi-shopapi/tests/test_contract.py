# tests/test_contract.py
"""Prueba de contrato de extremo a extremo: recorre un flujo completo de
negocio (registro -> catálogo -> checkout -> administración) verificando que
cada respuesta tiene exactamente los campos que el contrato público promete
(el mismo que consumen las apps Kotlin/React Native/Flutter). Si alguna capa
de la migración a Clean Architecture hubiera alterado un nombre de campo o
una forma de paginación, esta prueba lo detecta."""


def test_openapi_expone_las_31_rutas_del_contrato_original(client):
    paths = client.get("/openapi.json").json()["paths"]
    rutas_y_metodos = {
        (path, metodo.upper())
        for path, operaciones in paths.items()
        for metodo in operaciones
    }

    esperadas = {
        ("/api/health/", "GET"),
        ("/api/_debug/users-sample/", "GET"),
        ("/api/auth/register/", "POST"),
        ("/api/auth/login/", "POST"),
        ("/api/auth/me/", "GET"),
        ("/api/auth/token/refresh/", "POST"),
        ("/api/auth/token/verify/", "POST"),
        ("/api/auth/logout/", "POST"),
        ("/api/auth/password-reset/", "POST"),
        ("/api/auth/password-reset/confirm/", "POST"),
        ("/api/categories/", "GET"),
        ("/api/categories/", "POST"),
        ("/api/categories/stats/", "GET"),
        ("/api/categories/{category_id}/", "GET"),
        ("/api/categories/{category_id}/", "PATCH"),
        ("/api/categories/{category_id}/", "PUT"),
        ("/api/categories/{category_id}/", "DELETE"),
        ("/api/categories/{category_id}/products/", "GET"),
        ("/api/products/available/", "GET"),
        ("/api/products/stats/", "GET"),
        ("/api/products/", "GET"),
        ("/api/products/", "POST"),
        ("/api/products/{product_id}/", "GET"),
        ("/api/products/{product_id}/", "PATCH"),
        ("/api/products/{product_id}/", "PUT"),
        ("/api/products/{product_id}/", "DELETE"),
        ("/api/products/{product_id}/restock/", "POST"),
        ("/api/orders/stats/", "GET"),
        ("/api/orders/", "GET"),
        ("/api/orders/", "POST"),
        ("/api/orders/{order_id}/", "GET"),
        ("/api/orders/{order_id}/", "DELETE"),
        ("/api/orders/{order_id}/add-item/", "POST"),
        ("/api/orders/{order_id}/confirm/", "POST"),
        ("/api/orders/{order_id}/update-status/", "POST"),
        ("/api/users/profile/", "GET"),
        ("/api/users/profile/", "PATCH"),
        ("/api/users/change-password/", "POST"),
        ("/api/users/stats/", "GET"),
        ("/api/users/", "GET"),
        ("/api/users/", "POST"),
        ("/api/users/{user_id}/", "GET"),
        ("/api/users/{user_id}/", "PATCH"),
        ("/api/users/{user_id}/", "PUT"),
        ("/api/users/{user_id}/", "DELETE"),
        ("/api/users/{user_id}/toggle-active/", "POST"),
        ("/api/emails/send/", "POST"),
    }

    faltantes = esperadas - rutas_y_metodos
    assert not faltantes, f"Rutas del contrato original ausentes: {faltantes}"


def test_flujo_completo_de_negocio_preserva_el_contrato(staff_client, client):
    # ── Catálogo (staff) ───────────────────────────────────────────────
    categoria = staff_client.post("/api/categories/", json={"name": "Electrónica"}).json()
    assert set(categoria) == {
        "id", "name", "slug", "description", "is_active", "total_products", "created_at",
    }

    producto = staff_client.post(
        "/api/products/",
        json={"name": "Teclado", "price": "49.99", "stock": 20, "category_id": categoria["id"]},
    ).json()
    assert set(producto) == {
        "id", "name", "description", "price", "price_with_tax", "stock", "in_stock",
        "is_active", "category", "image_url", "created_at", "updated_at",
    }

    # ── Catálogo público (sin autenticación) ────────────────────────────
    disponibles = client.get("/api/products/available/")
    assert set(disponibles.json()) == {"count", "next", "previous", "results"}
    assert set(disponibles.json()["results"][0]) == set(producto)

    # ── Cliente: registro, carrito, checkout ────────────────────────────
    registro = client.post(
        "/api/auth/register/",
        json={"username": "cliente", "email": "cliente@test.com", "password": "clave12345", "password2": "clave12345"},
    )
    assert set(registro.json()) == {"access", "refresh", "user_id", "username", "email", "is_staff"}
    client.headers.update({"Authorization": f"Bearer {registro.json()['access']}"})

    orden = client.post("/api/orders/").json()
    orden = client.post(
        f"/api/orders/{orden['id']}/add-item/", json={"product_id": producto["id"], "quantity": 2}
    ).json()
    assert set(orden) == {
        "id", "username", "status", "total", "num_items", "items", "created_at", "updated_at",
    }
    assert set(orden["items"][0]) == {"id", "product", "quantity", "unit_price", "subtotal"}
    assert set(orden["items"][0]["product"]) == {"id", "name", "price", "stock", "is_active", "image_url"}

    confirmada = client.post(f"/api/orders/{orden['id']}/confirm/").json()
    assert confirmada["status"] == "confirmed"

    # ── Admin ve el pedido confirmado y lo mueve de estado ──────────────
    vista_staff = staff_client.get(f"/api/orders/{orden['id']}/").json()
    assert vista_staff["status"] == "confirmed"
    enviado = staff_client.post(
        f"/api/orders/{orden['id']}/update-status/", json={"status": "shipped"}
    ).json()
    assert enviado["status"] == "shipped"

    # ── Perfil del cliente refleja el pedido ────────────────────────────
    perfil = client.get("/api/users/profile/").json()
    assert set(perfil) == {
        "id", "username", "email", "first_name", "last_name", "is_staff", "is_active",
        "date_joined", "num_orders", "avatar_url",
    }
    assert perfil["num_orders"] == 1

    # ── Dashboards de estadísticas (staff) ───────────────────────────────
    for ruta, campos in [
        ("/api/categories/stats/", {"total", "active", "inactive", "detail"}),
        ("/api/products/stats/", {
            "total_active", "total_inactive", "out_of_stock", "avg_price", "max_price",
            "min_price", "total_stock",
        }),
        ("/api/orders/stats/", {"total_orders", "total_revenue", "by_status"}),
        ("/api/users/stats/", {"total", "active", "inactive", "staff"}),
    ]:
        respuesta = staff_client.get(ruta)
        assert respuesta.status_code == 200
        assert set(respuesta.json()) == campos