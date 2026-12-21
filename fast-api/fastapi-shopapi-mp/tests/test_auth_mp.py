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