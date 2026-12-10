from fastapi.testclient import TestClient

from src.main import app

client = TestClient(app)

# Существующие пользователи
users = [
    {
        'id': 1,
        'name': 'Ivan Ivanov',
        'email': 'i.i.ivanov@mail.com',
    },
    {
        'id': 2,
        'name': 'Petr Petrov',
        'email': 'p.p.petrov@mail.com',
    }
]

def test_get_existed_user():
    '''Получение существующего пользователя'''
    response = client.get("/api/v1/user", params={'email': users[0]['email']})
    assert response.status_code == 200
    assert response.json() == users[0]

def test_get_unexisted_user():
    '''Получение несуществующего пользователя'''
    response = client.get("/api/v1/user", params={"email": "missing@example.com"})
    assert response.status_code == 404
    assert response.json()["detail"] == "User not found"

def test_create_user_with_valid_email():
    '''Создание пользователя с уникальной почтой'''
    data = {"name": "New User", "email": "new@example.com"}
    response = client.post("/api/v1/user", json=data)
    assert response.status_code == 201
    user_id = response.json()
    response = client.get("/api/v1/user", params={"email": data["email"]})
    assert response.json() == {"id": user_id, **data}

def test_create_user_with_invalid_email():
    '''Создание пользователя с почтой, которую использует другой пользователь'''
    data = {"name": "Duplicate", "email": users[0]["email"]}
    response = client.post("/api/v1/user", json=data)
    assert response.status_code == 409

def test_delete_user():
    '''Удаление пользователя'''
    data = {"name": "Delete Me", "email": "delete@example.com"}
    assert client.post("/api/v1/user", json=data).status_code == 201
    response = client.delete("/api/v1/user", params={"email": data["email"]})
    assert response.status_code == 204
    assert client.get("/api/v1/user", params={"email": data["email"]}).status_code == 404