# Звіт до роботи
## Тема: Інтеграційне тестування
### Мета роботи: навчитися перевіряти спільну роботу кількох частин програми (вебмаршрут Flask, база даних SQLite, файлова система) за допомогою інтеграційних тестів на `pytest`, без заміни компонентів mock-об'єктами.

---
### Виконання роботи

#### 1. Підготовка
Встановлення залежностей:
```bash
pip install flask pytest
```
Запуск усіх тестів і одного окремого тесту:
```bash
pytest -v
pytest test_app.py::test_create_task -v
```

Файли роботи:
- [`app.py`](./app.py) — Flask-застосунок: створення, перегляд і видалення завдань, збереження в SQLite та експорт у JSON;
- [`test_app.py`](./test_app.py) — інтеграційні тести.

Кожен тест отримує через fixture `resources` окрему тимчасову базу `tasks.db` і файл `tasks.json` у папці `tmp_path`. Тому тести не залежать один від одного й не чіпають робочі дані, а після тесту тимчасові файли видаляються автоматично.

#### 2. Що було зроблено
1. Розібрали приклад `app.py` і базові тести `test_create_task`, `test_get_tasks`, `test_create_task_requires_title`.
1. :star: Додали перевірку **порожнього списку**: `test_export_empty_list` і `test_get_tasks_empty`.
1. :star: Додали перевірку **пошкодженого JSON-файла**: `test_export_overwrites_corrupted_json`.
1. :star: Додали тест, що створює **два завдання і перевіряє їх порядок у базі**: `test_two_tasks_order_in_db`.
1. :star: Додали тест **POST-запиту без поля `title`**: `test_post_without_title_field`. Також додали тест для `title`, що складається лише з пробілів: `test_post_with_blank_title`.
1. :fire: Додали маршрут **`DELETE /tasks/<int:task_id>`** і тести `test_delete_task` та `test_delete_missing_task`.

Новий маршрут видалення в `app.py`:
```python
@app.delete("/tasks/<int:task_id>")
def delete_task(task_id: int):
    with sqlite3.connect(db_path) as connection:
        cursor = connection.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
        deleted = cursor.rowcount
    if deleted == 0:
        return jsonify({"error": f"Завдання з id={task_id} не знайдено"}), 404

    # Після видалення оновлюємо JSON-файл, щоб він збігався з базою
    export_tasks(db_path, export_path)
    return jsonify({"deleted": task_id}), 200
```

#### 3. Які компоненти взаємодіють у кожному тесті

| Тест | HTTP (Flask) | SQLite | JSON-файл | Що перевіряється |
|---|:---:|:---:|:---:|---|
| `test_create_task` | ✅ POST | ✅ | ✅ | статус 201, запис у таблиці, запис у JSON |
| `test_get_tasks` | ✅ POST, GET | ✅ | — | статус 200, список у правильному порядку |
| `test_create_task_requires_title` | ✅ POST | — | ✅ | статус 400, файл не створено |
| `test_export_empty_list` | — | ✅ | ✅ | порожня база дає `[]` у файлі |
| `test_export_overwrites_corrupted_json` | ✅ POST | ✅ | ✅ | пошкоджений файл перезаписується коректним JSON |
| `test_two_tasks_order_in_db` | ✅ POST ×2 | ✅ | — | порядок записів і `id` у таблиці |
| `test_get_tasks_empty` | ✅ GET | ✅ | — | статус 200, порожній список |
| `test_post_without_title_field` | ✅ POST | ✅ | ✅ | статус 400, текст помилки, таблиця порожня, файлу немає |
| `test_post_with_blank_title` | ✅ POST | ✅ | — | статус 400 для `"   "` |
| `test_delete_task` | ✅ POST, DELETE, GET | ✅ | ✅ | статус 200, запис зник і з бази, і з JSON |
| `test_delete_missing_task` | ✅ DELETE | ✅ | ✅ | статус 404, дані не змінились |

#### 4. Приклади перевірок HTTP-відповіді, SQLite та JSON-файла
Перевірка **HTTP-відповіді** (статус і вміст JSON):
```python
response = client.post("/tasks", json={"description": "Без назви"})
assert response.status_code == 400
assert response.get_json() == {"error": "Поле title є обов'язковим"}
```
Перевірка **фактичного запису в SQLite**:
```python
rows = read_db(db_path)   # SELECT id, title FROM tasks ORDER BY id
assert [title for _, title in rows] == ["Перше", "Друге"]
assert rows[0][0] < rows[1][0]
```
Перевірка **JSON-файла**:
```python
export_path.write_text("{ це не json", encoding="utf-8")
with pytest.raises(json.JSONDecodeError):
    read_json(export_path)
client.post("/tasks", json={"title": "Нове завдання"})
assert read_json(export_path) == [{"id": 1, "title": "Нове завдання"}]
```
Перевірка **видалення** одразу в трьох місцях:
```python
response = client.delete(f"/tasks/{first_id}")
assert response.status_code == 200
assert read_db(db_path) == [(second_id, "Залишити")]
assert read_json(export_path) == [{"id": second_id, "title": "Залишити"}]
```

#### 5. Результат виконання pytest
![Результат pytest](./pictures/pytest_result.png "Результат pytest")

```text
collected 11 items
...
============================== 11 passed ==============================
```

#### 6. Юніт-тест та інтеграційний тест
- **юніт-тест** перевіряє одну функцію ізольовано, а залежності (база, файли) часто замінює mock-об'єктами;
- **інтеграційний тест** перевіряє спільну роботу кількох справжніх компонентів. У цій роботі це маршрут Flask, база SQLite і JSON-файл;
- **системний тест** перевіряє програму майже так, як нею користується кінцевий користувач (запущений сервер, реальні запити).

---
### Висновок:
- **Що зроблено в роботі:** протестовано Flask-застосунок для керування завданнями. Тести перевіряють повний шлях від HTTP-запиту до запису в SQLite та JSON-файлі. Додано маршрут `DELETE /tasks/<id>` і 8 нових тестів, разом 11 тестів.
- **Чи досягнуто мети роботи:** так. Усі тести проходять (`11 passed`).
- **Які нові знання отримано:** чим інтеграційний тест відрізняється від юніт-тесту; як працюють тестовий клієнт Flask (`app.test_client()`) і fixture `tmp_path`; як перевіряти не тільки відповідь сервера, а й фактичний стан бази та файлів.
- **Чи вдалось відповісти на всі питання:** так.
- **Чи вдалося виконати всі завдання:** так, включно із завданнями :star: та :fire:.
- **Чи виникли складності:** треба було врахувати, що після видалення JSON-файл має оновлюватися, а запит на видалення неіснуючого завдання має повертати `404` і не змінювати дані.
- **Feedback:** формат здачі через GitHub зручний, бо код, тести і звіт лежать разом.
- **Suggestions:** додати до прикладу приклад тесту з `pytest-cov`, щоб одразу бачити покриття коду.
