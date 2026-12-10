import json
import sqlite3

import pytest

from app import create_app, export_tasks, init_db


@pytest.fixture
def resources(tmp_path):
    """Окрема тимчасова база і JSON-файл для кожного тесту."""
    db_path = tmp_path / "tasks.db"
    export_path = tmp_path / "tasks.json"
    app = create_app(db_path, export_path)
    return app.test_client(), db_path, export_path


def read_db(db_path):
    """Повертає всі записи з таблиці tasks у порядку id."""
    with sqlite3.connect(db_path) as connection:
        return connection.execute("SELECT id, title FROM tasks ORDER BY id").fetchall()


def read_json(export_path):
    return json.loads(export_path.read_text(encoding="utf-8"))


# ---------- Базові тести з прикладу ----------

def test_create_task(resources):
    client, db_path, export_path = resources

    response = client.post("/tasks", json={"title": "Вивчити pytest"})

    assert response.status_code == 201
    assert response.get_json()["title"] == "Вивчити pytest"
    with sqlite3.connect(db_path) as connection:
        row = connection.execute("SELECT title FROM tasks").fetchone()
    assert row == ("Вивчити pytest",)
    assert read_json(export_path)[0]["title"] == "Вивчити pytest"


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


# ---------- Тестування файлів ----------

def test_export_empty_list(tmp_path):
    """⭐ Порожня база -> у JSON-файлі порожній список."""
    db_path = tmp_path / "tasks.db"
    export_path = tmp_path / "tasks.json"
    init_db(db_path)

    export_tasks(db_path, export_path)

    assert export_path.exists()
    assert read_json(export_path) == []


def test_export_overwrites_corrupted_json(resources):
    """⭐ Пошкоджений JSON-файл не ламає застосунок і перезаписується коректними даними."""
    client, _, export_path = resources
    export_path.write_text("{ це не json", encoding="utf-8")

    # Переконуємося, що файл справді пошкоджений
    with pytest.raises(json.JSONDecodeError):
        read_json(export_path)

    response = client.post("/tasks", json={"title": "Нове завдання"})

    assert response.status_code == 201
    assert read_json(export_path) == [{"id": 1, "title": "Нове завдання"}]


# ---------- Тестування бази даних ----------

def test_two_tasks_order_in_db(resources):
    """⭐ Два завдання зберігаються в базі в порядку створення."""
    client, db_path, _ = resources

    first = client.post("/tasks", json={"title": "Перше"})
    second = client.post("/tasks", json={"title": "Друге"})

    assert first.status_code == 201 and second.status_code == 201
    rows = read_db(db_path)
    assert [title for _, title in rows] == ["Перше", "Друге"]
    assert rows[0][0] < rows[1][0]  # id першого менший за id другого
    assert first.get_json()["id"] == rows[0][0]
    assert second.get_json()["id"] == rows[1][0]


# ---------- Тестування вебзастосунку ----------

def test_get_tasks_empty(resources):
    """GET на порожній базі повертає 200 і порожній список."""
    client, _, _ = resources

    response = client.get("/tasks")

    assert response.status_code == 200
    assert response.get_json() == []


def test_post_without_title_field(resources):
    """⭐ POST без поля title -> 400, повідомлення про помилку, нічого не записано."""
    client, db_path, export_path = resources

    response = client.post("/tasks", json={"description": "Без назви"})

    assert response.status_code == 400
    assert response.get_json() == {"error": "Поле title є обов'язковим"}
    assert read_db(db_path) == []
    assert not export_path.exists()


def test_post_with_blank_title(resources):
    """title з одних пробілів теж вважається порожнім."""
    client, db_path, _ = resources

    response = client.post("/tasks", json={"title": "   "})

    assert response.status_code == 400
    assert read_db(db_path) == []


def test_delete_task(resources):
    """🔥 DELETE /tasks/<id> видаляє запис і з бази, і з JSON-файла."""
    client, db_path, export_path = resources
    first_id = client.post("/tasks", json={"title": "Видалити мене"}).get_json()["id"]
    second_id = client.post("/tasks", json={"title": "Залишити"}).get_json()["id"]

    response = client.delete(f"/tasks/{first_id}")

    assert response.status_code == 200
    assert response.get_json() == {"deleted": first_id}
    assert read_db(db_path) == [(second_id, "Залишити")]
    assert read_json(export_path) == [{"id": second_id, "title": "Залишити"}]
    assert [t["title"] for t in client.get("/tasks").get_json()] == ["Залишити"]


def test_delete_missing_task(resources):
    """DELETE неіснуючого завдання -> 404, дані не змінюються."""
    client, db_path, export_path = resources
    client.post("/tasks", json={"title": "Єдине"})

    response = client.delete("/tasks/999")

    assert response.status_code == 404
    assert "error" in response.get_json()
    assert read_db(db_path) == [(1, "Єдине")]
    assert read_json(export_path) == [{"id": 1, "title": "Єдине"}]
