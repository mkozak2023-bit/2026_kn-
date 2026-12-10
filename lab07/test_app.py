import json
import sqlite3

import pytest

from app import create_app, export_tasks


@pytest.fixture
def resources(tmp_path):
    db_path = tmp_path / "tasks.db"
    export_path = tmp_path / "tasks.json"
    app = create_app(db_path, export_path)
    return app.test_client(), db_path, export_path


def test_create_task(resources):
    client, db_path, export_path = resources

    response = client.post("/tasks", json={"title": "Вивчити pytest"})

    assert response.status_code == 201
    assert response.get_json()["title"] == "Вивчити pytest"
    with sqlite3.connect(db_path) as connection:
        row = connection.execute("SELECT title FROM tasks").fetchone()
    assert row == ("Вивчити pytest",)
    assert json.loads(export_path.read_text(encoding="utf-8"))[0]["title"] == "Вивчити pytest"


def test_get_tasks(resources):
    client, _, _ = resources
    client.post("/tasks", json={"title": "Перше завдання"})
    client.post("/tasks", json={"title": "Друге завдання"})

    response = client.get("/tasks")

    assert response.status_code == 200
    assert [task["title"] for task in response.get_json()] == [
        "Перше завдання",
        "Друге завдання",
    ]


def test_create_task_requires_title(resources):
    client, _, export_path = resources

    response = client.post("/tasks", json={})

    assert response.status_code == 400
    assert not export_path.exists()


def read_rows(db_path):
    with sqlite3.connect(db_path) as connection:
        return connection.execute("SELECT id, title FROM tasks ORDER BY id").fetchall()


def test_export_empty_list(resources):
    _, db_path, export_path = resources

    export_tasks(db_path, export_path)

    assert json.loads(export_path.read_text(encoding="utf-8")) == []


def test_corrupted_json_is_restored_from_database(resources):
    client, _, export_path = resources
    export_path.write_text("{broken", encoding="utf-8")
    with pytest.raises(json.JSONDecodeError):
        json.loads(export_path.read_text(encoding="utf-8"))

    response = client.post("/tasks", json={"title": "Відновити файл"})

    assert response.status_code == 201
    assert json.loads(export_path.read_text(encoding="utf-8")) == [
        {"id": 1, "title": "Відновити файл"}
    ]


def test_two_tasks_order_in_database(resources):
    client, db_path, _ = resources

    client.post("/tasks", json={"title": "Перше"})
    client.post("/tasks", json={"title": "Друге"})

    assert read_rows(db_path) == [(1, "Перше"), (2, "Друге")]


@pytest.mark.parametrize("payload", [{"name": "x"}, {"title": "   "}, {"title": 5}, ["x"]])
def test_create_task_rejects_invalid_title(resources, payload):
    client, db_path, export_path = resources

    response = client.post("/tasks", json=payload)

    assert response.status_code == 400
    assert "error" in response.get_json()
    assert read_rows(db_path) == []
    assert not export_path.exists()


def test_delete_task(resources):
    client, db_path, export_path = resources
    client.post("/tasks", json={"title": "Видалити"})
    client.post("/tasks", json={"title": "Залишити"})

    response = client.delete("/tasks/1")

    assert response.status_code == 204
    assert read_rows(db_path) == [(2, "Залишити")]
    assert json.loads(export_path.read_text(encoding="utf-8")) == [
        {"id": 2, "title": "Залишити"}
    ]


def test_delete_missing_task(resources):
    client, _, _ = resources

    response = client.delete("/tasks/999")

    assert response.status_code == 404
