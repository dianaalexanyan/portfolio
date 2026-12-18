import pytest
from fastapi.testclient import TestClient

from show_manager.api import create_app
from show_manager.database import Base, engine


@pytest.fixture
def client():
    Base.metadata.drop_all(engine)
    return TestClient(create_app())


def add_show(client, title="Dark", genre="sci-fi", duration=60, rating=8.7):
    response = client.post(
        "/shows", json={"title": title, "genre": genre, "duration": duration, "rating": rating}
    )
    assert response.status_code == 201
    return response.json()["id"]


def add_user(client, name="Anna"):
    response = client.post("/users", json={"name": name})
    assert response.status_code == 201
    return response.json()["id"]


def test_show_create_update_delete(client):
    show = add_show(client)
    assert client.patch(f"/shows/{show}", json={"rating": 9}).json()["rating"] == 9
    assert client.get(f"/shows/{show}").json()["title"] == "Dark"
    assert client.delete(f"/shows/{show}").status_code == 204
    assert client.get(f"/shows/{show}").status_code == 404
    assert client.delete(f"/shows/{show}").status_code == 404


def test_duplicates_and_bad_values_are_rejected(client):
    add_show(client)
    good = {"title": "Dark", "genre": "sci-fi", "duration": 60, "rating": 8}
    assert client.post("/shows", json=good).status_code == 400
    assert client.post("/shows", json=good | {"title": "New", "rating": 11}).status_code == 422


def test_watching_moves_a_show_out_of_the_watchlist(client):
    user, show = add_user(client), add_show(client)
    client.post(f"/users/{user}/watchlist/{show}")
    assert len(client.get(f"/users/{user}/watchlist").json()) == 1

    client.post(f"/users/{user}/watched/{show}", params={"rating": 7})
    client.post(f"/users/{user}/watched/{show}", params={"rating": 9})  # rate again
    assert client.get(f"/users/{user}/watchlist").json() == []
    assert [w["user_rating"] for w in client.get(f"/users/{user}/watched").json()] == [9]
    assert client.get(f"/users/{user}/stats").json() == {
        "total_minutes": 60, "watched_count": 1, "genres": {"sci-fi": 1},
    }


def test_recommendations_follow_watched_genres(client):
    user = add_user(client)
    seen = add_show(client)
    add_show(client, title="Arrival")
    add_show(client, title="Friends", genre="comedy")
    client.post(f"/users/{user}/watched/{seen}", params={"rating": 9})
    picks = client.get(f"/users/{user}/recommendations").json()["recommendations"]
    assert [p["title"] for p in picks] == ["Arrival"]


def test_new_user_does_not_inherit_a_deleted_users_history(client):
    user, show = add_user(client), add_show(client)
    client.post(f"/users/{user}/watched/{show}", params={"rating": 9})
    client.delete(f"/users/{user}")

    new_user = add_user(client, name="Maria")
    assert new_user == user  # SQLite reuses the ID, which is what exposed the bug
    assert client.get(f"/users/{new_user}/watched").json() == []


def test_deleting_a_show_removes_it_from_history(client):
    user, show = add_user(client), add_show(client)
    client.post(f"/users/{user}/watched/{show}", params={"rating": 9})
    client.delete(f"/shows/{show}")
    assert client.get(f"/users/{user}/watched").json() == []
