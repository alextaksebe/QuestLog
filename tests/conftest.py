from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from database import Base
from fastapi.testclient import TestClient
from main import app, get_db
from models import User, Quest, Category
from dotenv import load_dotenv
from passlib.hash import bcrypt
import pytest
import os

load_dotenv()

TEST_DATABASE_URL = os.getenv("TEST_DATABASE_URL")

engine_test = create_engine(TEST_DATABASE_URL)

TestingSessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine_test
)

@pytest.fixture
def db():
    Base.metadata.create_all(bind=engine_test)
    db = TestingSessionLocal()
    yield db
    db.close()
    Base.metadata.drop_all(bind=engine_test)

def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db

@pytest.fixture
def client(db):
    with TestClient(app) as client:
        yield client

@pytest.fixture
def test_user(db):
    user = User(
        username="Evgenia",
        email="evgenia@example.com",
        password=bcrypt.hash("12345")
    )

    db.add(user)
    db.commit()
    db.refresh(user)

    return user

@pytest.fixture
def test_category(db):
    category = Category(
        name="Health",
        user_id=1,
    )

    db.add(category),
    db.commit()
    db.refresh(category)

    return category
