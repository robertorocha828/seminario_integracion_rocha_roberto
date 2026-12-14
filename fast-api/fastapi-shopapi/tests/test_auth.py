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