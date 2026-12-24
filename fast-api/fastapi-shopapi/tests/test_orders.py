# tests/test_orders.py
def _crear_producto(staff_client, stock=10, price="15.00"):
    cat = staff_client.post("/api/categories/", json={"name": "Ropa"}).json()
    return staff_client.post(
        "/api/products/",
        json={"name": "Camisa", "price": price, "stock": stock, "category_id": cat["id"]},
    ).json()


def _cliente(client):
    client.headers.pop("Authorization", None)
    client.post(
        "/api/auth/register/",
        json={"username": "cliente", "email": "cliente@test.com", "password": "clave12345", "password2": "clave12345"},
    )
    login = client.post("/api/auth/login/", json={"username": "cliente", "password": "clave12345"})
    client.headers.update({"Authorization": f"Bearer {login.json()['access']}"})
    return client


def test_crear_pedido_vacio(staff_client, client):
    producto = _crear_producto(staff_client)
    cliente = _cliente(client)
    response = cliente.post("/api/orders/")
    assert response.status_code == 201
    assert response.json()["status"] == "pending"
    assert response.json()["num_items"] == 0


def test_add_item_descuenta_stock_y_recalcula_total(staff_client, client):
    producto = _crear_producto(staff_client, stock=10, price="15.00")
    cliente = _cliente(client)
    orden = cliente.post("/api/orders/").json()

    response = cliente.post(
        f"/api/orders/{orden['id']}/add-item/", json={"product_id": producto["id"], "quantity": 3}
    )
    assert response.status_code == 200
    body = response.json()
    assert body["total"] == "45.00"
    assert body["num_items"] == 1

    inventario = staff_client.get(f"/api/products/{producto['id']}/").json()
    assert inventario["stock"] == 7


def test_add_item_upsert_incrementa_cantidad(staff_client, client):
    producto = _crear_producto(staff_client, stock=10)
    cliente = _cliente(client)
    orden = cliente.post("/api/orders/").json()
    cliente.post(f"/api/orders/{orden['id']}/add-item/", json={"product_id": producto["id"], "quantity": 2})
    response = cliente.post(f"/api/orders/{orden['id']}/add-item/", json={"product_id": producto["id"], "quantity": 1})
    assert response.status_code == 200
    assert response.json()["num_items"] == 1
    assert response.json()["items"][0]["quantity"] == 3


def test_add_item_stock_insuficiente(staff_client, client):
    producto = _crear_producto(staff_client, stock=2)
    cliente = _cliente(client)
    orden = cliente.post("/api/orders/").json()
    response = cliente.post(f"/api/orders/{orden['id']}/add-item/", json={"product_id": producto["id"], "quantity": 5})
    assert response.status_code == 400
    assert "non_field_errors" in response.json()


def test_confirmar_pedido_sin_items_falla(staff_client, client):
    _crear_producto(staff_client)
    cliente = _cliente(client)
    orden = cliente.post("/api/orders/").json()
    response = cliente.post(f"/api/orders/{orden['id']}/confirm/")
    assert response.status_code == 400
    assert response.json() == {"error": "Cannot confirm an order with no items."}


def test_confirmar_pedido_completo(staff_client, client):
    producto = _crear_producto(staff_client)
    cliente = _cliente(client)
    orden = cliente.post("/api/orders/").json()
    cliente.post(f"/api/orders/{orden['id']}/add-item/", json={"product_id": producto["id"], "quantity": 1})
    response = cliente.post(f"/api/orders/{orden['id']}/confirm/")
    assert response.status_code == 200
    assert response.json()["status"] == "confirmed"


def test_add_item_a_pedido_confirmado_falla(staff_client, client):
    producto = _crear_producto(staff_client)
    cliente = _cliente(client)
    orden = cliente.post("/api/orders/").json()
    cliente.post(f"/api/orders/{orden['id']}/add-item/", json={"product_id": producto["id"], "quantity": 1})
    cliente.post(f"/api/orders/{orden['id']}/confirm/")
    response = cliente.post(f"/api/orders/{orden['id']}/add-item/", json={"product_id": producto["id"], "quantity": 1})
    assert response.status_code == 400
    assert response.json() == {"error": 'Cannot modify an order with status "confirmed".'}


def test_un_cliente_no_puede_ver_pedido_de_otro(staff_client, client):
    producto = _crear_producto(staff_client)
    cliente = _cliente(client)
    orden = cliente.post("/api/orders/").json()

    client.post(
        "/api/auth/register/",
        json={"username": "otro", "email": "otro@test.com", "password": "clave12345", "password2": "clave12345"},
    )
    login_otro = client.post("/api/auth/login/", json={"username": "otro", "password": "clave12345"})
    client.headers.update({"Authorization": f"Bearer {login_otro.json()['access']}"})

    response = client.get(f"/api/orders/{orden['id']}/")
    assert response.status_code == 404

def test_staff_ve_todas_las_ordenes_cliente_solo_las_suyas(staff_client, client):
    producto = _crear_producto(staff_client)
    cliente = _cliente(client)
    cliente.post("/api/orders/")
    cliente.post("/api/orders/")

    respuesta_staff = staff_client.get("/api/orders/")
    assert respuesta_staff.json()["count"] >= 2

    respuesta_cliente = cliente.get("/api/orders/")
    assert respuesta_cliente.json()["count"] == 2


def test_update_status_solo_staff(staff_client, client):
    producto = _crear_producto(staff_client)
    cliente = _cliente(client)
    orden = cliente.post("/api/orders/").json()

    rechazado = cliente.post(f"/api/orders/{orden['id']}/update-status/", json={"status": "shipped"})
    assert rechazado.status_code == 403

    aceptado = staff_client.post(f"/api/orders/{orden['id']}/update-status/", json={"status": "shipped"})
    assert aceptado.status_code == 200
    assert aceptado.json()["status"] == "shipped"


def test_update_status_invalido(staff_client, client):
    producto = _crear_producto(staff_client)
    cliente = _cliente(client)
    orden = cliente.post("/api/orders/").json()
    response = staff_client.post(f"/api/orders/{orden['id']}/update-status/", json={"status": "no-existe"})
    assert response.status_code == 400
    assert "error" in response.json()


def test_order_stats_solo_staff(staff_client, client):
    cliente = _cliente(client)
    rechazado = cliente.get("/api/orders/stats/")
    assert rechazado.status_code == 403

    aceptado = staff_client.get("/api/orders/stats/")
    assert aceptado.status_code == 200
    assert "by_status" in aceptado.json()