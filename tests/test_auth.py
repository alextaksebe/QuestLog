from http.client import responses
from fastapi.testclient import TestClient
from main import app
from models import User, Quest, Category
from passlib.hash import bcrypt


client = TestClient(app)

def test_register_user(client, db):
    response = client.post(
        "/register",
        data={
            "username": "Evgenia",
            "email": "evgenia@example.com",
            "password": "12345",
            "confirm_password": "12345"
        },
        follow_redirects=False
    )

    user = db.query(User).filter(User.email == "evgenia@example.com").first()

    assert user is not None
    assert user.username == "Evgenia"
    assert user.email == "evgenia@example.com"
    assert user.password != "12345"
    assert response.status_code == 303

def test_register_with_different_passwords(client):
    response = client.post(
        "/register",
        data={
            "username": "Evgenia",
            "email": "evgenia@example.com",
            "password": "12345",
            "confirm_password": "54321",
        }
    )
    assert response.json()["message"] == "Passwords do not match"
    assert response.status_code == 400


def test_login_user(client, db, test_user):
    response = client.post(
        "/login",
        data={
            "email": "evgenia@example.com",
            "password": "12345",
        },
        follow_redirects = False
    )

    user = db.query(User).filter(User.email == "evgenia@example.com").first()

    assert user is not None
    assert user.username == "Evgenia"
    assert user.password != "12345"
    assert bcrypt.verify("12345", user.password)
    assert user.level == 1
    assert user.xp == 0
    assert response.status_code == 303


def test_login_user_wrong_password(client, db, test_user):
    response = client.post(
        "/login",
        data={
            "email": "evgenia@example.com",
            "password": "1234567",
        },
        follow_redirects=False
    )

    user = db.query(User).filter(User.email == "evgenia@example.com").first()

    assert user.password != "12345"
    assert response.status_code == 401
    assert response.json()["message"] == "Wrong email or password"


def test_add_quest(client, db, test_user, test_category):
    response = client.post(
        "/add_quest",
        data={
            "title": "learn 10 words",
            "description": "some description",
            "difficulty": "medium",
            "user_id": 1,
            "category_quest": 1,
        },
        follow_redirects=False
    )

    quest = db.query(Quest).filter(Quest.title == "learn 10 words").first()

    assert quest is not None
    assert quest.title == "learn 10 words"
    assert quest.reward_xp == 25
    assert quest.is_done == False
    assert quest.category_id == 1
    assert response.status_code == 303