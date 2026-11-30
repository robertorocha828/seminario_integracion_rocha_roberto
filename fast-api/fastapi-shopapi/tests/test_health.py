# tests/test_health.py
def test_health_check(client):
    response = client.get("/api/health/")
    assert response.status_code == 200
    assert response.json() == {"status": "ok", "version": "1.0"}


def test_debug_users_sample(client):
    response = client.get("/api/_debug/users-sample/")
    assert response.status_code == 200
    body = response.json()
    assert body["username"] == "usuario_demo"
    assert "hashed_password" not in body