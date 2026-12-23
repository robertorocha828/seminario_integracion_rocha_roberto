# tests/test_products.py
def _crear_categoria(staff_client, name="Hogar"):
    return staff_client.post("/api/categories/", json={"name": name}).json()


def test_create_product(staff_client):
    cat = _crear_categoria(staff_client)
    response = staff_client.post(
        "/api/products/",
        json={"name": "Lámpara", "price": "20.00", "stock": 5, "category_id": cat["id"]},
    )
    assert response.status_code == 201
    body = response.json()
    assert body["price_with_tax"] == 23.0
    assert body["category"]["id"] == cat["id"]


def test_create_product_precio_invalido(staff_client):
    cat = _crear_categoria(staff_client)
    response = staff_client.post(
        "/api/products/", json={"name": "X", "price": "0.00", "stock": 1, "category_id": cat["id"]}
    )
    assert response.status_code == 400
    assert response.json() == {"price": ["Price must be greater than 0."]}


def test_create_product_categoria_inactiva(staff_client):
    cat = _crear_categoria(staff_client)
    staff_client.patch(f"/api/categories/{cat['id']}/", json={"is_active": False})
    response = staff_client.post(
        "/api/products/", json={"name": "X", "price": "1.00", "stock": 1, "category_id": cat["id"]}
    )
    assert response.status_code == 400
    assert response.json() == {
        "detail": "Invalid category_id: category does not exist or is not active."
    }


def test_available_products_solo_con_stock_y_activos(staff_client, client):
    cat = _crear_categoria(staff_client)
    staff_client.post(
        "/api/products/", json={"name": "Disponible", "price": "1", "stock": 3, "category_id": cat["id"]}
    )
    staff_client.post(
        "/api/products/", json={"name": "Agotado", "price": "1", "stock": 0, "category_id": cat["id"]}
    )
    response = client.get("/api/products/available/")
    assert response.status_code == 200
    body = response.json()
    assert body["count"] == 1
    assert body["results"][0]["name"] == "Disponible"


def test_restock_product(staff_client):
    cat = _crear_categoria(staff_client)
    creado = staff_client.post(
        "/api/products/", json={"name": "P", "price": "1", "stock": 5, "category_id": cat["id"]}
    ).json()
    response = staff_client.post(f"/api/products/{creado['id']}/restock/", json={"quantity": 10})
    assert response.status_code == 200
    assert response.json() == {"id": creado["id"], "name": "P", "new_stock": 15}


def test_restock_cantidad_invalida(staff_client):
    cat = _crear_categoria(staff_client)
    creado = staff_client.post(
        "/api/products/", json={"name": "P", "price": "1", "stock": 5, "category_id": cat["id"]}
    ).json()
    response = staff_client.post(f"/api/products/{creado['id']}/restock/", json={"quantity": -3})
    assert response.status_code == 400
    assert response.json() == {"error": "Quantity must be a positive integer."}


def test_update_product_json(staff_client):
    cat = _crear_categoria(staff_client)
    creado = staff_client.post(
        "/api/products/", json={"name": "P", "price": "1", "stock": 5, "category_id": cat["id"]}
    ).json()
    response = staff_client.patch(f"/api/products/{creado['id']}/", json={"stock": 99})
    assert response.status_code == 200
    assert response.json()["stock"] == 99


def test_product_stats(staff_client):
    cat = _crear_categoria(staff_client)
    staff_client.post("/api/products/", json={"name": "A", "price": "10", "stock": 0, "category_id": cat["id"]})
    staff_client.post("/api/products/", json={"name": "B", "price": "20", "stock": 5, "category_id": cat["id"]})
    response = staff_client.get("/api/products/stats/")
    assert response.status_code == 200
    body = response.json()
    assert body["total_active"] == 2
    assert body["out_of_stock"] == 1
    assert body["avg_price"] == 15.0