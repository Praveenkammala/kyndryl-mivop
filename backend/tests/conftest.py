import os
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

os.environ["AI_PROVIDER"] = "demo"
os.environ["OPENAI_API_KEY"] = ""

from app.core.database import Base, get_db
from app.main import app
from app.models.entities import Tenant
from app.services.intelligence_engine import run_full_intelligence
from app.services.modernization_engine import assess_modernization
from app.services.seed_service import seed_all


@pytest.fixture(scope="module")
def db_session_factory():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
        future=True,
    )
    Base.metadata.create_all(bind=engine)
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine, future=True)

    db = TestingSessionLocal()
    seed_all(db)
    for t in db.query(Tenant).all():
        run_full_intelligence(db, t.id)
        assess_modernization(db, t.id)
    db.close()
    return TestingSessionLocal


@pytest.fixture()
def client(db_session_factory):
    def override_get_db():
        db = db_session_factory()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()


def login_as(client: TestClient, email: str, password: str = "MivopDemo!2026") -> dict:
    resp = client.post("/api/v1/auth/login", json={"email": email, "password": password})
    assert resp.status_code == 200, resp.text
    return resp.json()
