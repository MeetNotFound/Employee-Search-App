from datetime import date

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.core.database import Base, get_db
from app.main import app
from app.models import Employee

engine = create_engine(
    "sqlite://",
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(
    bind=engine, autoflush=False, expire_on_commit=False
)

SEED = [
    ("Rahul Sharma", "rahul.sharma@company.com", "Engineering", "Software Engineer", "2021-06-14"),
    ("Rahul Verma", "rahul.verma@company.com", "Data Science", "Data Scientist", "2022-01-10"),
    ("Priya Nair", "priya.nair@company.com", "Engineering", "Senior Software Engineer", "2019-03-02"),
    ("Amit Kumar", "amit.kumar@company.com", "Sales", "Sales Manager", "2018-07-30"),
]


@pytest.fixture()
def db_session():
    Base.metadata.create_all(engine)
    with TestingSessionLocal() as session:
        for name, email, department, designation, joining in SEED:
            session.add(
                Employee(
                    name=name,
                    email=email,
                    department=department,
                    designation=designation,
                    date_of_joining=date.fromisoformat(joining),
                )
            )
        session.commit()
        yield session
    Base.metadata.drop_all(engine)


@pytest.fixture()
def client(db_session):
    def override_get_db():
        yield db_session

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()
