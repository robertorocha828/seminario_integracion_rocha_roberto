# tests/test_emails.py
def test_enviar_a_usuario_especifico(staff_client):
    cliente = staff_client.post(
        "/api/users/", json={"username": "destino", "email": "destino@test.com", "password": "clave12345"}
    ).json()

    response = staff_client.post(
        "/api/emails/send/",
        json={"subject": "Hola", "message": "Promoción especial", "user_id": cliente["id"]},
    )
    assert response.status_code == 200
    assert response.json() == {"detail": "Correo enviado a 1 usuario(s).", "sent": 1, "failed": 0}


def test_enviar_a_usuario_staff_falla(staff_client):
    otro_staff = staff_client.post(
        "/api/users/",
        json={"username": "staff2", "email": "staff2@test.com", "password": "clave12345", "is_staff": True},
    ).json()
    response = staff_client.post(
        "/api/emails/send/",
        json={"subject": "Hola", "message": "x", "user_id": otro_staff["id"]},
    )
    assert response.status_code == 400
    assert response.json() == {"detail": "Usuario no encontrado, inactivo o es staff."}


def test_envio_masivo_sin_user_id(staff_client):
    staff_client.post("/api/users/", json={"username": "m1", "email": "m1@test.com", "password": "clave12345"})
    staff_client.post("/api/users/", json={"username": "m2", "email": "m2@test.com", "password": "clave12345"})

    response = staff_client.post("/api/emails/send/", json={"subject": "Hola a todos", "message": "x"})
    assert response.status_code == 200
    body = response.json()
    assert body["sent"] >= 2
    assert body["failed"] == 0


def test_enviar_notificacion_requiere_staff(client):
    response = client.post("/api/emails/send/", json={"subject": "x", "message": "y"})
    assert response.status_code in (401, 403)