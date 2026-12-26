# tests/test_users_admin.py
def test_create_user_como_staff(staff_client):
    response = staff_client.post(
        "/api/users/",
        json={"username": "nuevo", "email": "nuevo@test.com", "password": "clave12345", "is_staff": True},
    )
    assert response.status_code == 201
    body = response.json()
    assert body["is_staff"] is True
    assert body["num_orders"] == 0


def test_create_user_username_duplicado(staff_client):
    staff_client.post("/api/users/", json={"username": "dup", "email": "dup@test.com", "password": "clave12345"})
    response = staff_client.post("/api/users/", json={"username": "dup", "email": "otro@test.com", "password": "clave12345"})
    assert response.status_code == 400
    assert response.json() == {"detail": "This username is already taken."}


def test_list_users_requiere_staff(client):
    response = client.get("/api/users/")
    assert response.status_code in (401, 403)


def test_list_users_como_staff(staff_client):
    staff_client.post("/api/users/", json={"username": "a", "email": "a@test.com", "password": "clave12345"})
    response = staff_client.get("/api/users/")
    assert response.status_code == 200
    assert response.json()["count"] >= 2  # admin + a


def test_update_user_patch(staff_client):
    creado = staff_client.post(
        "/api/users/", json={"username": "b", "email": "b@test.com", "password": "clave12345"}
    ).json()
    response = staff_client.patch(f"/api/users/{creado['id']}/", json={"is_staff": True})
    assert response.status_code == 200
    assert response.json()["is_staff"] is True


def test_toggle_active(staff_client):
    creado = staff_client.post(
        "/api/users/", json={"username": "c", "email": "c@test.com", "password": "clave12345"}
    ).json()
    response = staff_client.post(f"/api/users/{creado['id']}/toggle-active/")
    assert response.status_code == 200
    assert response.json() == {"message": "User deactivated.", "is_active": False}


def test_delete_user(staff_client):
    creado = staff_client.post(
        "/api/users/", json={"username": "d", "email": "d@test.com", "password": "clave12345"}
    ).json()
    response = staff_client.delete(f"/api/users/{creado['id']}/")
    assert response.status_code == 204
    assert staff_client.get(f"/api/users/{creado['id']}/").status_code == 404


def test_user_stats(staff_client):
    staff_client.post("/api/users/", json={"username": "e", "email": "e@test.com", "password": "clave12345", "is_staff": True})
    response = staff_client.get("/api/users/stats/")
    assert response.status_code == 200
    body = response.json()
    assert body["total"] >= 2
    assert body["staff"] >= 2