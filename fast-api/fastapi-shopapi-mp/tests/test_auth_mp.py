def _register(client, username="roberto_rocha", email="roberto.rocha@example.com", password="clave12345"):
    return client.post(
        "/api/auth/register/",
        json={
            "username": username,
            "email": email,
            "password": password,
            "password2": password,
        },
    )


def test_register_devuelve_tokens(client):
    response = _register(client)
    assert response.status_code == 201
    body = response.json()
    assert body["username"] == "roberto_rocha"
    assert "access" in body and "refresh" in body


def test_register_username_duplicado(client):
    _register(client)
    response = _register(client, email="hernan.varas@example.com")
    assert response.status_code == 400
    assert response.json() == {"username": ["This username is already taken."]}


def test_register_email_duplicado(client):
    _register(client)
    response = _register(client, username="hernan_varas")
    assert response.status_code == 400
    assert response.json() == {"email": ["This email is already registered."]}


def test_register_passwords_distintas(client):
    response = client.post(
        "/api/auth/register/",
        json={
            "username": "christian_canar",
            "email": "christian.canar@example.com",
            "password": "clave12345",
            "password2": "otraclave",
        },
    )
    assert response.status_code == 400
    assert response.json() == {"password2": ["Passwords do not match."]}


def test_login_correcto(client):
    _register(client)
    response = client.post("/api/auth/login/", json={"username": "roberto_rocha", "password": "clave12345"})
    assert response.status_code == 200
    assert response.json()["username"] == "roberto_rocha"


def test_login_password_incorrecta(client):
    _register(client)
    response = client.post("/api/auth/login/", json={"username": "roberto_rocha", "password": "incorrecta"})
    assert response.status_code == 401
    assert response.json() == {"detail": "Invalid username or password."}


def test_login_usuario_inexistente(client):
    response = client.post("/api/auth/login/", json={"username": "carlos_banos", "password": "x"})
    assert response.status_code == 401
    assert response.json() == {"detail": "Invalid username or password."}


# ── Página 7: me, refresh, verify y logout ───────────────────────────────────
def test_me_requiere_token_valido(client):
    _register(client)
    login = client.post("/api/auth/login/", json={"username": "roberto_rocha", "password": "clave12345"})
    access = login.json()["access"]
    response = client.get("/api/auth/me/", headers={"Authorization": f"Bearer {access}"})
    assert response.status_code == 200
    assert response.json()["username"] == "roberto_rocha"


def test_me_sin_token_falla(client):
    response = client.get("/api/auth/me/")
    assert response.status_code in (401, 403)


def test_refresh_rota_el_token_y_blacklistea_el_anterior(client):
    _register(client)
    login = client.post("/api/auth/login/", json={"username": "roberto_rocha", "password": "clave12345"})
    refresh = login.json()["refresh"]

    primero = client.post("/api/auth/token/refresh/", json={"refresh": refresh})
    assert primero.status_code == 200
    assert "access" in primero.json()

    reuso = client.post("/api/auth/token/refresh/", json={"refresh": refresh})
    assert reuso.status_code == 401
    assert reuso.json() == {"detail": "Token is invalid or expired."}


def test_verify_token_valido_e_invalido(client):
    _register(client)
    login = client.post("/api/auth/login/", json={"username": "roberto_rocha", "password": "clave12345"})
    access = login.json()["access"]

    ok = client.post("/api/auth/token/verify/", json={"token": access})
    assert ok.status_code == 200
    assert ok.json() == {}

    mal = client.post("/api/auth/token/verify/", json={"token": "no-es-un-jwt"})
    assert mal.status_code == 401


def test_logout_requiere_refresh(client):
    _register(client)
    login = client.post("/api/auth/login/", json={"username": "roberto_rocha", "password": "clave12345"})
    access = login.json()["access"]

    sin_refresh = client.post(
        "/api/auth/logout/",
        json={},
        headers={"Authorization": f"Bearer {access}"},
    )
    assert sin_refresh.status_code == 400
    assert sin_refresh.json() == {"error": "Refresh token is required."}


def test_logout_exitoso_y_reuso_falla(client):
    _register(client)
    login = client.post("/api/auth/login/", json={"username": "roberto_rocha", "password": "clave12345"})
    access = login.json()["access"]
    refresh = login.json()["refresh"]

    ok = client.post(
        "/api/auth/logout/",
        json={"refresh": refresh},
        headers={"Authorization": f"Bearer {access}"},
    )
    assert ok.status_code == 200
    assert ok.json() == {"message": "Session closed successfully."}

    reuso = client.post(
        "/api/auth/logout/",
        json={"refresh": refresh},
        headers={"Authorization": f"Bearer {access}"},
    )
    assert reuso.status_code == 400
    assert reuso.json() == {"error": "Token is invalid or expired."}