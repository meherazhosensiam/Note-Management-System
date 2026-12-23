import os, tempfile
os.environ["DATABASE_URL"] = f"sqlite:///{tempfile.mkdtemp()}/test.db"
from fastapi.testclient import TestClient
from app.main import app
from app.auth.security import create_token

c = TestClient(app)

def user(name):
    creds = {"username": name, "password": "correct-horse-9"}
    assert c.post("/auth/register", json=creds).status_code == 201
    token = c.post("/auth/login", data=creds).json()["access_token"]
    return {"Authorization": f"Bearer {token}"}

def test_crud_and_attacks():
    a, b = user("alice"), user("bobby")
    r = c.post("/notes", json={"title": "secret"}, headers=a)
    assert r.status_code == 201
    url = f"/notes/{r.json()['id']}"
    assert c.get(url, headers=a).status_code == 200
    assert c.patch(url, json={"done": True}, headers=a).json()["done"]
    assert c.put(url, json={"title": "new"}, headers=a).status_code == 200

    # no token, bad token, expired token
    assert c.post("/notes", json={"title": "x"}).status_code == 401
    assert c.delete(url).status_code == 401
    for bad in ("garbage", create_token(1, minutes=-1)):
        assert c.get(url, headers={"Authorization": f"Bearer {bad}"}).status_code == 401

    # user B against user A's note
    assert c.get(url, headers=b).status_code == 403
    assert c.patch(url, json={"title": "pwned"}, headers=b).status_code == 403
    assert c.delete(url, headers=b).status_code == 403
    assert c.get("/notes", headers=b).json() == []

    # mass assignment and validation
    assert c.patch(url, json={"owner_id": 2}, headers=a).status_code == 422
    assert c.patch(url, json={"title": None}, headers=a).status_code == 422

    assert c.delete(url, headers=a).status_code == 204
    assert c.get(url, headers=a).status_code == 404

    # logout kills the old token
    assert c.post("/auth/logout", headers=a).status_code == 204
    assert c.get("/notes", headers=a).status_code == 401
