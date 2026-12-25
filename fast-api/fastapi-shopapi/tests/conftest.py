# tests/conftest.py
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

from app.infrastructure.db.database import Base, get_db
from app.presentation.main import app

TEST_DATABASE_URL = "sqlite:///:memory:"

engine = create_engine(
    TEST_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db


@pytest.fixture(scope="function", autouse=True)
def reset_database():
    import app.infrastructure.db.models  # noqa: F401 — registra las tablas en Base.metadata

    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)


@pytest.fixture()
def client() -> TestClient:
    return TestClient(app)


@pytest.fixture()
def db_session() -> Session: # type: ignore
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()

@pytest.fixture()
def staff_client(client: TestClient, db_session: Session):
    """Registra un usuario, lo promueve a staff directamente en la BD y
    devuelve el TestClient con el header Authorization ya puesto."""
    from app.infrastructure.db.models import UserModel

    register = client.post(
        "/api/auth/register/",
        json={
            "username": "admin",
            "email": "admin@test.com",
            "password": "clave12345",
            "password2": "clave12345",
        },
    )
    user_id = register.json()["user_id"]

    model = db_session.get(UserModel, user_id)
    model.is_staff = True
    db_session.commit()

    login = client.post("/api/auth/login/", json={"username": "admin", "password": "clave12345"})
    access = login.json()["access"]
    client.headers.update({"Authorization": f"Bearer {access}"})
    return client

@pytest.fixture()
def staff_client(client: TestClient, db_session: Session):
    """Registra un usuario, lo promueve a staff directamente en la BD y
    devuelve el TestClient con el header Authorization ya puesto."""
    from app.infrastructure.db.models import UserModel

    register = client.post(
        "/api/auth/register/",
        json={
            "username": "admin",
            "email": "admin@test.com",
            "password": "clave12345",
            "password2": "clave12345",
        },
    )
    user_id = register.json()["user_id"]

    model = db_session.get(UserModel, user_id)
    model.is_staff = True
    db_session.commit()

    login = client.post("/api/auth/login/", json={"username": "admin", "password": "clave12345"})
    access = login.json()["access"]
    client.headers.update({"Authorization": f"Bearer {access}"})
    return client

@pytest.fixture()
def staff_client(db_session: Session):
    """TestClient INDEPENDIENTE (no comparte instancia con el fixture
    `client`) autenticado como un usuario promovido a staff directamente en
    la BD."""
    from app.infrastructure.db.models import UserModel

    admin = TestClient(app)
    register = admin.post(
        "/api/auth/register/",
        json={
            "username": "admin",
            "email": "admin@test.com",
            "password": "clave12345",
            "password2": "clave12345",
        },
    )
    user_id = register.json()["user_id"]

    model = db_session.get(UserModel, user_id)
    model.is_staff = True
    db_session.commit()

    login = admin.post("/api/auth/login/", json={"username": "admin", "password": "clave12345"})
    access = login.json()["access"]
    admin.headers.update({"Authorization": f"Bearer {access}"})
    return admin