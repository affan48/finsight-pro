import os
import uuid
import pytest
from typing import Generator
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session
from app.core.config import settings
from app.core.database import Base, get_db
from app.main import app
from app.models.company import Company
from app.models.account import Account, AccountType

# Connect to the isolated dedicated PostgreSQL database for testing
TEST_DATABASE_URL = os.getenv(
    "TEST_DATABASE_URL",
    settings.DATABASE_URL.replace("/finsight_pro", "/finsight_pro_test")
)

engine = create_engine(TEST_DATABASE_URL, pool_pre_ping=True)
TestingSessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine,
    expire_on_commit=False
)


@pytest.fixture(scope="session", autouse=True)
def setup_test_tables():
    Base.metadata.create_all(bind=engine)
    yield

@pytest.fixture
def db_session() -> Generator[Session, None, None]:
    connection = engine.connect()
    transaction = connection.begin()
    session = TestingSessionLocal(bind=connection)
    
    yield session
    
    session.close()
    transaction.rollback()
    connection.close()


@pytest.fixture
def client(db_session: Session) -> Generator[TestClient, None, None]:
    def override_get_db():
        try:
            yield db_session
        finally:
            pass

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()

@pytest.fixture
def test_company(db_session: Session) -> Company:
    company = Company(
        name="Test FinSight Corp",
        legal_name="Test FinSight Corp Inc.",
        currency="USD",
        fiscal_year_start_month=1,
        tax_id="12-3456789",
        timezone="America/New_York",
    )
    db_session.add(company)
    db_session.commit()
    db_session.refresh(company)
    return company

@pytest.fixture
def second_company(db_session: Session) -> Company:
    company = Company(
        name="Other Corp",
        legal_name="Other Corp Ltd.",
        currency="EUR",
        fiscal_year_start_month=4,
        tax_id="98-7654321",
        timezone="Europe/London",
    )
    db_session.add(company)
    db_session.commit()
    db_session.refresh(company)
    return company

