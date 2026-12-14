# tests/test_auth.py
def _register(client, username="ana", email="ana@test.com", password="clave12345"):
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
    assert body["username"] == "ana"
    assert "access" in body and "refresh" in body


def test_register_username_duplicado(client):
    _register(client)
    response = _register(client, email="otra@test.com")
    assert response.status_code == 400
    assert response.json() == {"username": ["This username is already taken."]}


def test_register_email_duplicado(client):
    _register(client)
    response = _register(client, username="otra")
    assert response.status_code == 400
    assert response.json() == {"email": ["This email is already registered."]}


def test_register_passwords_distintas(client):
    response = client.post(
        "/api/auth/register/",
        json={
            "username": "bob",
            "email": "bob@test.com",
            "password": "clave12345",
            "password2": "otraclave",
        },
    )
    assert response.status_code == 400
    assert response.json() == {"password2": ["Passwords do not match."]}


def test_login_correcto(client):
    _register(client)
    response = client.post("/api/auth/login/", json={"username": "ana", "password": "clave12345"})
    assert response.status_code == 200
    assert response.json()["username"] == "ana"


def test_login_password_incorrecta(client):
    _register(client)
    response = client.post("/api/auth/login/", json={"username": "ana", "password": "incorrecta"})
    assert response.status_code == 401
    assert response.json() == {"detail": "Invalid username or password."}


def test_login_usuario_inexistente(client):
    response = client.post("/api/auth/login/", json={"username": "nadie", "password": "x"})
    assert response.status_code == 401
    assert response.json() == {"detail": "Invalid username or password."}

# tests/test_auth.py — se añade al final del archivo de la página 6
def test_me_requiere_token_valido(client):
    _register(client)
    login = client.post("/api/auth/login/", json={"username": "ana", "password": "clave12345"})
    access = login.json()["access"]
    response = client.get("/api/auth/me/", headers={"Authorization": f"Bearer {access}"})
    assert response.status_code == 200
    assert response.json()["username"] == "ana"


def test_me_sin_token_falla(client):
    response = client.get("/api/auth/me/")
    assert response.status_code in (401, 403)


def test_refresh_rota_el_token_y_blacklistea_el_anterior(client):
    _register(client)
    login = client.post("/api/auth/login/", json={"username": "ana", "password": "clave12345"})
    refresh = login.json()["refresh"]

    primero = client.post("/api/auth/token/refresh/", json={"refresh": refresh})
    assert primero.status_code == 200
    assert "access" in primero.json()

    reuso = client.post("/api/auth/token/refresh/", json={"refresh": refresh})
    assert reuso.status_code == 401
    assert reuso.json() == {"detail": "Token is invalid or expired."}


def test_verify_token_valido_e_invalido(client):
    _register(client)
    login = client.post("/api/auth/login/", json={"username": "ana", "password": "clave12345"})
    access = login.json()["access"]

    ok = client.post("/api/auth/token/verify/", json={"token": access})
    assert ok.status_code == 200
    assert ok.json() == {}

    mal = client.post("/api/auth/token/verify/", json={"token": "no-es-un-jwt"})
    assert mal.status_code == 401


def test_logout_requiere_refresh(client):
    _register(client)
    login = client.post("/api/auth/login/", json={"username": "ana", "password": "clave12345"})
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
    login = client.post("/api/auth/login/", json={"username": "ana", "password": "clave12345"})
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

# tests/test_password_reset.py
def _register(client, username="ana", email="ana@test.com", password="clave12345"):
    return client.post(
        "/api/auth/register/",
        json={
            "username": username,
            "email": email,
            "password": password,
            "password2": password,
        },
    )


def test_request_reset_email_existente_incluye_link_en_debug(client):
    _register(client)
    response = client.post("/api/auth/password-reset/", json={"email": "ana@test.com"})
    assert response.status_code == 200
    body = response.json()
    assert body["detail"] == "Si el correo está registrado, recibirás un enlace de recuperación."
    assert "reset_link_dev_only" in body  # settings.debug=True en el entorno de pruebas


def test_request_reset_email_inexistente_misma_respuesta(client):
    response = client.post("/api/auth/password-reset/", json={"email": "nadie@test.com"})
    assert response.status_code == 200
    body = response.json()
    assert body["detail"] == "Si el correo está registrado, recibirás un enlace de recuperación."
    assert "reset_link_dev_only" not in body


def _extraer_uid_token(reset_link: str) -> tuple[str, str]:
    query = reset_link.split("?", 1)[1]
    partes = dict(p.split("=", 1) for p in query.split("&"))
    return partes["uid"], partes["token"]


def test_flujo_completo_confirmar_y_login_con_nueva_password(client):
    _register(client)
    solicitud = client.post("/api/auth/password-reset/", json={"email": "ana@test.com"})
    uid, token = _extraer_uid_token(solicitud.json()["reset_link_dev_only"])

    confirm = client.post(
        "/api/auth/password-reset/confirm/",
        json={"uid": uid, "token": token, "new_password": "nuevaclave1", "new_password2": "nuevaclave1"},
    )
    assert confirm.status_code == 200
    assert confirm.json() == {"detail": "Contraseña actualizada correctamente."}

    login_viejo = client.post("/api/auth/login/", json={"username": "ana", "password": "clave12345"})
    assert login_viejo.status_code == 401

    login_nuevo = client.post("/api/auth/login/", json={"username": "ana", "password": "nuevaclave1"})
    assert login_nuevo.status_code == 200


def test_confirm_token_reusado_falla(client):
    _register(client)
    solicitud = client.post("/api/auth/password-reset/", json={"email": "ana@test.com"})
    uid, token = _extraer_uid_token(solicitud.json()["reset_link_dev_only"])
    payload = {"uid": uid, "token": token, "new_password": "nuevaclave1", "new_password2": "nuevaclave1"}

    primero = client.post("/api/auth/password-reset/confirm/", json=payload)
    assert primero.status_code == 200

    segundo = client.post("/api/auth/password-reset/confirm/", json=payload)
    assert segundo.status_code == 400
    assert segundo.json() == {"token": ["Token inválido o expirado."]}


def test_confirm_password_corta(client):
    response = client.post(
        "/api/auth/password-reset/confirm/",
        json={"uid": "AQ", "token": "x", "new_password": "corta", "new_password2": "corta"},
    )
    assert response.status_code == 400
    assert response.json() == {"new_password": ["Ensure this field has at least 8 characters."]}


def test_confirm_passwords_no_coinciden(client):
    _register(client)
    solicitud = client.post("/api/auth/password-reset/", json={"email": "ana@test.com"})
    uid, token = _extraer_uid_token(solicitud.json()["reset_link_dev_only"])

    response = client.post(
        "/api/auth/password-reset/confirm/",
        json={"uid": uid, "token": token, "new_password": "nuevaclave1", "new_password2": "otradistinta"},
    )
    assert response.status_code == 400
    assert response.json() == {"new_password2": ["Las contraseñas no coinciden."]}