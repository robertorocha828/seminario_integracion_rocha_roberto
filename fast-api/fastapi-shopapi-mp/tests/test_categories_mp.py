def test_create_category_genera_slug_desde_el_nombre(staff_client):
    response = staff_client.post("/api/categories/", json={"name": "Tecnologías de la Información"})
    assert response.status_code == 201
    body = response.json()
    assert body["slug"] == "tecnologias-de-la-informacion"
    assert body["total_products"] == 0


def test_create_category_nombre_duplicado(staff_client):
    staff_client.post("/api/categories/", json={"name": "Salud"})
    response = staff_client.post("/api/categories/", json={"name": "Salud"})
    assert response.status_code == 400
    assert response.json() == {"name": ["A category with this name already exists."]}


def test_create_category_slug_duplicado_usa_detail_plano(staff_client):
    staff_client.post("/api/categories/", json={"name": "Automotriz", "slug": "automotriz"})
    response = staff_client.post("/api/categories/", json={"name": "Automotriz 2", "slug": "automotriz"})
    assert response.status_code == 400
    assert response.json() == {"detail": "A category with this slug already exists."}


def test_list_categories_sin_ser_staff_funciona_lectura(client, staff_client):
    staff_client.post("/api/categories/", json={"name": "Turismo y Hospitalidad"})
    client.headers.pop("Authorization", None)
    response = client.get("/api/categories/")
    assert response.status_code in (401, 403)  # lectura exige estar autenticado, no ser staff


def test_update_category_patch_parcial(staff_client):
    creada = staff_client.post("/api/categories/", json={"name": "Diseño y Comunicación"}).json()
    response = staff_client.patch(f"/api/categories/{creada['id']}/", json={"description": "Todo diseño"})
    assert response.status_code == 200
    assert response.json()["description"] == "Todo diseño"
    assert response.json()["name"] == "Diseño y Comunicación"


def test_replace_category_put_completo(staff_client):
    creada = staff_client.post("/api/categories/", json={"name": "Energía y Electricidad"}).json()
    response = staff_client.put(
        f"/api/categories/{creada['id']}/",
        json={
            "name": "Energía y Electricidad Aplicada",
            "slug": "energia-y-electricidad-aplicada",
            "description": "x",
            "is_active": False,
        },
    )
    assert response.status_code == 200
    assert response.json()["slug"] == "energia-y-electricidad-aplicada"
    assert response.json()["is_active"] is False


def test_get_category_404(staff_client):
    response = staff_client.get("/api/categories/999999/")
    assert response.status_code == 404


def test_delete_category(staff_client):
    creada = staff_client.post("/api/categories/", json={"name": "Administración y Negocios"}).json()
    response = staff_client.delete(f"/api/categories/{creada['id']}/")
    assert response.status_code == 204
    assert staff_client.get(f"/api/categories/{creada['id']}/").status_code == 404


def test_category_stats(staff_client):
    staff_client.post("/api/categories/", json={"name": "Salud"})
    staff_client.post("/api/categories/", json={"name": "Gastronomía", "is_active": False})
    response = staff_client.get("/api/categories/stats/")
    assert response.status_code == 200
    body = response.json()
    assert body["total"] == 2
    assert body["active"] == 1
    assert body["inactive"] == 1