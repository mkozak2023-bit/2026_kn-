# Звіт до роботи
## Тема: Інтеграційне тестування
### Мета роботи: протестувати спільну роботу вебмаршрутів Flask, бази даних SQLite та JSON-файла

---
### Виконання роботи
* Результати виконання завдань:
    1. Встановили залежності та запустили тести:
       ```bash
       pip install -r requirements.txt
       pytest -v
       ```
    1. Додали перевірки порожнього списку та пошкодженого JSON-файла.
    1. Додали тест порядку двох завдань у базі.
    1. Перевірили статуси 200, 201, 400 та POST-запит без поля `title`.
    1. Створили маршрут `DELETE /tasks/<int:task_id>` і тести видалення (204 та 404).
    1. Виправили перевірку `title`: некоректний тип тепер дає 400 замість 500.

* Взаємодія компонентів:

| Тести | Компоненти | Перевірки |
|---|---|---|
| створення завдання | HTTP, SQLite, JSON | статус 201, запис у таблиці та файлі |
| отримання списку | HTTP, SQLite | статус 200, порядок |
| некоректний POST | HTTP, SQLite, файли | статус 400, нічого не збережено |
| експорт порожнього списку | SQLite, JSON | файл містить порожній список |
| пошкоджений JSON | HTTP, SQLite, JSON | файл відновлено з бази |
| видалення | HTTP, SQLite, JSON | статус 204 або 404 |

* Код: [app.py](./app.py), [test_app.py](./test_app.py)

* Результат виконання:
```text
============================= test session starts ==============================
platform linux -- Python 3.12.3, pytest-9.2.0, pluggy-1.7.0 -- /usr/bin/python
rootdir: /home/claude/lab
plugins: platformdirs-4.13.0
collecting ... collected 12 items

test_app.py::test_create_task PASSED                                     [  8%]
test_app.py::test_get_tasks PASSED                                       [ 16%]
test_app.py::test_create_task_requires_title PASSED                      [ 25%]
test_app.py::test_export_empty_list PASSED                               [ 33%]
test_app.py::test_corrupted_json_is_restored_from_database PASSED        [ 41%]
test_app.py::test_two_tasks_order_in_database PASSED                     [ 50%]
test_app.py::test_create_task_rejects_invalid_title[payload0] PASSED     [ 58%]
test_app.py::test_create_task_rejects_invalid_title[payload1] PASSED     [ 66%]
test_app.py::test_create_task_rejects_invalid_title[payload2] PASSED     [ 75%]
test_app.py::test_create_task_rejects_invalid_title[payload3] PASSED     [ 83%]
test_app.py::test_delete_task PASSED                                     [ 91%]
test_app.py::test_delete_missing_task PASSED                             [100%]

============================== 12 passed in 0.17s ==============================
```

---
### Висновок:
- **Що зроблено в роботі:** протестовано Flask-застосунок і додано видалення завдань.
- **Чи досягнуто мети роботи:** так, усі 12 тестів пройдено.
- **Які нові знання отримано:** використання тестового клієнта Flask і `tmp_path`, перевірка даних у SQLite та JSON.
- **Чи вдалось відповісти на всі питання:** так.
- **Чи вдалося виконати всі завдання:** усі завдання з інтеграційного тестування виконано.
- **Чи виникли складності:** початковий код міг завершитися помилкою, якщо `title` не був рядком.
- **Чи подобається такий формат здачі роботи (Feedback):** так, код і звіт зручно переглядати в одному репозиторії.
- **Побажання для покращення (Suggestions):** додати приклад тестування оновлення завдань.
