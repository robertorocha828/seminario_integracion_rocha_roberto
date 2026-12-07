# tests/test_health_mp.py
# Autor: Roberto Rocha - Admisiones del Instituto Central Técnico
def test_health_check(client):
    response = client.get("/api/health/")
    assert response.status_code == 200
    assert response.json() == {"status": "ok", "version": "1.0"}


def test_debug_aspirantes_sample(client):
    response = client.get("/api/_debug/aspirantes-sample/")
    assert response.status_code == 200
    body = response.json()
    assert body["username"] == "roberto_rocha"
    assert body["first_name"] == "Roberto"
    assert body["last_name"] == "Rocha"
    assert "hashed_password" not in body
