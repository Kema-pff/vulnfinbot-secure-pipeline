import pytest

from app import create_app
from app.routes import MAX_MESSAGE_LENGTH


@pytest.fixture()
def client():
    return create_app().test_client()


def test_health(client):
    r = client.get("/health")
    assert r.status_code == 200
    assert r.get_json() == {"status": "healthy"}


def test_chat_success(client):
    r = client.post("/api/chat", json={"message": "How can I manage my monthly budget?"})
    assert r.status_code == 200
    assert r.get_json() == {"response": "You can start by tracking your income and expenses."}


def test_empty_message(client):
    for m in ("", "   "):
        assert client.post("/api/chat", json={"message": m}).status_code == 400


def test_missing_message(client):
    assert client.post("/api/chat", json={}).status_code == 400
    assert client.post("/api/chat", json={"text": "hi"}).status_code == 400


def test_invalid_json(client):
    r = client.post("/api/chat", data="{not json", content_type="application/json")
    assert r.status_code == 400
    assert "Traceback" not in r.get_data(as_text=True)


def test_wrong_content_type(client):
    assert client.post("/api/chat", data="message=hi").status_code == 415


def test_too_long_message(client):
    r = client.post("/api/chat", json={"message": "a" * (MAX_MESSAGE_LENGTH + 1)})
    assert r.status_code == 413


def test_max_length_ok(client):
    assert client.post("/api/chat", json={"message": "a" * MAX_MESSAGE_LENGTH}).status_code == 200


@pytest.mark.parametrize("bad", [123, 1.5, True, ["a"], {"a": 1}])
def test_unexpected_types(client, bad):
    assert client.post("/api/chat", json={"message": bad}).status_code == 400


@pytest.mark.parametrize("body", ["[]", '"str"', "42", "null"])
def test_non_object_body(client, body):
    r = client.post("/api/chat", data=body, content_type="application/json")
    assert r.status_code == 400


def test_unknown_route_and_method(client):
    assert client.get("/nope").status_code == 404
    assert client.get("/api/chat").status_code == 405


def test_security_headers(client):
    h = client.get("/health").headers
    assert h["X-Content-Type-Options"] == "nosniff"
    assert h["Cross-Origin-Resource-Policy"] == "same-origin"
