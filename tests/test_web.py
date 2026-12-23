from fastapi.testclient import TestClient
from app.main import app

def test_web_forms():
    c = TestClient(app, headers={"origin": "http://testserver"})
    creds = {"username": "webuser", "password": "correct-horse-9"}
    assert c.post("/web/register", data=creds).status_code == 201
    assert "password:" in c.post("/web/register", data={**creds, "password": "1"}).text
    assert "Signed in as webuser" in c.post("/web/login", data=creds).text
    r = c.post("/web/notes", data={"title": "<script>x</script>", "body": "hi"})
    assert "&lt;script&gt;" in r.text and "<script>" not in r.text
    assert c.post("/web/logout", headers={"origin": "http://evil.example"}).status_code == 403
    old = c.cookies["token"]
    assert "Signed in" not in c.post("/web/logout").text
    c.cookies.set("token", old)
    assert "Signed in" not in c.get("/").text
