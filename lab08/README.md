[![Python application (lab07 tests)](https://github.com/mkozak2023-bit/2026_kn-/actions/workflows/python-app.yml/badge.svg)](https://github.com/mkozak2023-bit/2026_kn-/actions/workflows/python-app.yml)
[![Manual workflow](https://github.com/mkozak2023-bit/2026_kn-/actions/workflows/manual.yml/badge.svg)](https://github.com/mkozak2023-bit/2026_kn-/actions/workflows/manual.yml)
[![Cron workflow](https://github.com/mkozak2023-bit/2026_kn-/actions/workflows/cron.yml/badge.svg)](https://github.com/mkozak2023-bit/2026_kn-/actions/workflows/cron.yml)

# Звіт до роботи
## Тема: Автоматизація запуску тестів через GitHub Actions
### Мета роботи: навчитися налаштовувати GitHub Actions: створювати Workflow із шаблону та вручну, запускати їх при push, вручну (з параметрами) і за розкладом cron, створювати кілька Workflow та завдань (jobs), задавати умови `if` і додавати бейджі статусу в `README.md`.

---
### Виконання роботи

Усі Workflow знаходяться у папці [`.github/workflows`](../.github/workflows) у корені репозиторію (GitHub шукає їх лише там):

| Файл | Назва (`name`) | Коли запускається | Що робить |
|---|---|---|---|
| [`python-app.yml`](../.github/workflows/python-app.yml) | Python application (lab07 tests) | `push` і `pull_request` у `main`, вручну | flake8, запуск програми з лаб. 2, тести `lab07` + покриття коду |
| [`manual.yml`](../.github/workflows/manual.yml) | Manual workflow | тільки вручну, з параметрами | 4 завдання (jobs), умови `if` для кроків і завдань |
| [`cron.yml`](../.github/workflows/cron.yml) | Cron workflow | за розкладом `30 21 * * 4` і вручну | показує подію запуску, запускає програму з лаб. 2 |

Сторінка всіх запусків: <https://github.com/mkozak2023-bit/2026_kn-/actions>

#### 1. Створення першого Workflow з шаблону
1. Узяли шаблон **`Python application`** з вкладки `Actions` і змінили назву Workflow на `Python application (lab07 tests)`.
1. :star: Розібрали, що робить шаблон:
    - `on: push / pull_request` запускає Workflow при кожному push або pull request у гілку `main`;
    - `runs-on: ubuntu-latest` виконує завдання на віртуальній машині Ubuntu від GitHub;
    - `actions/checkout` завантажує код репозиторію на цю машину;
    - `actions/setup-python` встановлює потрібну версію Python (у нас 3.12);
    - `Install dependencies` встановлює `flake8`, `pytest` і залежності з `requirements.txt`;
    - `Lint with flake8` перевіряє код: збірка зупиняється лише при синтаксичних помилках і невизначених іменах, решта зауважень виводиться як попередження;
    - `Test with pytest` запускає тести.
1. Шлях до `requirements.txt` змінили на `lab07/requirements.txt`, бо файл лежить у папці роботи, а не в корені.
1. Переконалися, що у вкладці `Actions` з'явився новий Workflow і перший запуск (після push) пройшов успішно:

![Запуск Python application](./pictures/python_app_run.png "Запуск Python application")

#### 2. Редагування Workflow
1. :star: Додали крок `Run Python`, який запускає програму з попередніх занять. Це клас `MyName` з лабораторної №2, скопійований у [`lab08/my_name.py`](./my_name.py):
    ```yml
    - name: Run Python
      run: |
        cd lab08
        python ./my_name.py
        echo "--- Вміст users.txt ---"
        cat users.txt
    ```
1. Крок `Test with pytest` тепер запускає інтеграційні тести з [`lab07`](../lab07/README.md) і одразу рахує покриття коду (`pytest-cov`). Крок `Coverage summary` записує таблицю покриття у звіт запуску (Job Summary):
    ```yml
    - name: Test with pytest
      run: |
        cd lab07
        pytest -v --cov=app --cov-report=term-missing --cov-report=xml
    ```
1. Результат кроків у лозі GitHub Actions:
    ```text
    Розпочинаємо створювати об'єкти!
    ...
    We are done. We create 4 names! Class total_names: 5
    --- Вміст users.txt ---
    User #1: Bohdan (Bohdan@itcollege.lviv.ua)
    User #2: Marta (Marta@itcollege.lviv.ua)
    User #4: Anonymous (Anonymous@itcollege.lviv.ua)
    User #5: Oleg (Oleg@itcollege.lviv.ua)

    collecting ... collected 11 items
    test_app.py::test_create_task PASSED                                     [  9%]
    test_app.py::test_get_tasks PASSED                                       [ 18%]
    test_app.py::test_create_task_requires_title PASSED                      [ 27%]
    test_app.py::test_export_empty_list PASSED                               [ 36%]
    test_app.py::test_export_overwrites_corrupted_json PASSED                [ 45%]
    test_app.py::test_two_tasks_order_in_db PASSED                           [ 54%]
    test_app.py::test_get_tasks_empty PASSED                                 [ 63%]
    test_app.py::test_post_without_title_field PASSED                        [ 72%]
    test_app.py::test_post_with_blank_title PASSED                           [ 81%]
    test_app.py::test_delete_task PASSED                                     [ 90%]
    test_app.py::test_delete_missing_task PASSED                             [100%]

    Name     Stmts   Miss  Cover   Missing
    --------------------------------------
    app.py      40      0   100%
    --------------------------------------
    TOTAL       40      0   100%
    ============================== 11 passed in 0.41s ==============================
    ```
1. Для зручності у Visual Studio Code можна встановити розширення `GitHub Actions`: воно підсвічує синтаксис і підказує директиви у `.yml` файлах.

#### 3. Запуск Workflow вручну та по Cron
1. Для ручного запуску додали директиву `workflow_dispatch`. Після цього у вкладці `Actions` з'являється кнопка `Run workflow`.
1. :star: Передали у Workflow вхідні параметри. Їх два: текстовий `name` (за замовчуванням `Executer`) і `run_tests` (галочка `true`/`false`):
    ```yml
    on:
      workflow_dispatch:
        inputs:
          name:
            description: "Кого привітати"
            required: true
            default: "Executer"
            type: string
          run_tests:
            description: "Запустити тести lab07?"
            required: false
            default: false
            type: boolean
    ```
1. :star: Для запуску за розкладом задали інший день тижня та іншу годину: **щочетверга о 21:30 UTC** (23:30 за Києвом). Вираз перевірили на [crontab.guru](https://crontab.guru/#30_21_*_*_4):
    ```yml
    on:
      schedule:
        - cron: '30 21 * * 4'
      workflow_dispatch:
    ```
    Крок `Only on schedule` має умову `if: github.event_name == 'schedule'`, тому виконується лише при запуску за розкладом. При ручному запуску він пропускається. Щоб не витрачати безкоштовні хвилини, Workflow виконали один раз вручну. Запуск за розкладом відбувається раз на тиждень і триває близько 10 секунд.

![Запуск Cron workflow](./pictures/cron_run.png "Запуск Cron workflow")

#### 4. Створення декількох Workflow або завдань
1. :star: Створили три файли з різними іменами та різними значеннями `name`. У вкладці `Actions` вони відображаються як три окремі Workflow (ліворуч у списку), а праворуч видно всі запуски:

![Workflow у вкладці Actions](./pictures/actions_list.png "Workflow у вкладці Actions")

2. :star: Створили власні завдання (jobs) у `manual.yml`:
    - `Greeting job` показує параметри і вітається;
    - `Run first Job` і `Run Second Job` виконуються **паралельно** після `Greeting job` (`needs: greeting`);
    - `Run lab07 tests` чекає на обидва попередні завдання (`needs: [first_job, second_job]`) і запускає тести.
    ```yml
    jobs:
      greeting:
        name: Greeting job
        ...
      first_job:
        name: Run first Job
        needs: greeting
        steps:
          - name: First
            run: |
              echo "First"
              echo "Workflow запустив: ${{ github.actor }}"
      second_job:
        name: Run Second Job
        needs: greeting
        steps:
          - name: Second
            run: |
              echo "Second"
              python3 --version
      tests:
        name: Run lab07 tests
        needs: [first_job, second_job]
        if: inputs.run_tests
        ...
    ```
    Результат запуску з параметрами `name = Student`, `run_tests = true`. Виконались усі 4 завдання, на схемі видно їх порядок:

![Manual workflow з параметрами](./pictures/manual_with_name.png "Manual workflow з параметрами")

#### 5. Перевірка умов для запуску завдань або кроків
1. Крок `Send greeting` виконується лише тоді, коли передано ім'я, відмінне від `Executer`:
    ```yml
    - name: Send greeting
      if: github.event.inputs.name != 'Executer'
      run: echo "Hello ${{ github.event.inputs.name }}"
    ```
1. :star: Власні умови:
    - крок `No name given` має протилежну умову (`== 'Executer'`), тому виконується, коли ім'я не передано;
    - **завдання** `Run lab07 tests` має умову `if: inputs.run_tests`. Без галочки воно пропускається повністю;
    - у `cron.yml` крок `Only on schedule` виконується лише при запуску за розкладом.
1. Перевірили обидва варіанти:

    | Запуск | `Send greeting` | `No name given` | `Run lab07 tests` | Вивід |
    |---|---|---|---|---|
    | `name = Executer`, `run_tests = false` | пропущено | виконано | пропущено | `Ім'я не передано, крок 'Send greeting' пропущено` |
    | `name = Student`, `run_tests = true` | виконано | пропущено | виконано | `Hello Student` |

    Запуск зі значеннями за замовчуванням. Перекреслений кружечок означає, що крок `Send greeting` і завдання `Run lab07 tests` пропущені:

![Пропущені крок і завдання](./pictures/manual_default_skipped.png "Пропущені крок і завдання")

#### 6. Баджі та статуси
1. Для кожного Workflow створили бейдж (`...` → `Create status badge`) і вставили їх у першу стрічку головного [`README.md`](../README.md) та цього звіту:
    ```markdown
    [![Manual workflow](https://github.com/mkozak2023-bit/2026_kn-/actions/workflows/manual.yml/badge.svg)](https://github.com/mkozak2023-bit/2026_kn-/actions/workflows/manual.yml)
    ```

![Бейджі на головній сторінці](./pictures/readme_badges.png "Бейджі на головній сторінці")

#### 7. Інтеграція з Coverage (додатково)
Покриття коду рахується прямо у Workflow за допомогою `pytest-cov` (крок `Test with pytest`), а таблиця з результатом записується у підсумок запуску (`$GITHUB_STEP_SUMMARY`). Покриття `lab07/app.py` становить **100%**. Також створюється файл `coverage.xml` у форматі, який приймає [codecov.io](https://about.codecov.io/). Для відправки звіту на codecov.io потрібно увійти на сайт через GitHub-акаунт власника репозиторію та підключити репозиторій. Після цього достатньо додати крок `codecov/codecov-action`.

---
### Висновок:
- **Що зроблено в роботі:** створено три Workflow GitHub Actions: на основі шаблону `Python application` (перевірка flake8, запуск програми з лаб. 2, тести `lab07` з покриттям коду), ручний з параметрами та кількома завданнями, і Workflow за розкладом cron. Додано умови `if` для кроків і завдань та бейджі статусу в `README.md`.
- **Чи досягнуто мети роботи:** так. Усі Workflow запускаються і завершуються успішно, тести проходять (`11 passed`, покриття 100%).
- **Які нові знання отримано:** структура `.yml` файлу Workflow (`on`, `jobs`, `steps`, `runs-on`, `uses`, `run`); тригери `push`, `pull_request`, `workflow_dispatch` (з `inputs`) і `schedule` (cron); залежності між завданнями через `needs` та паралельний запуск; умови `if` для кроків і завдань; бейджі статусу.
- **Чи вдалось відповісти на всі питання:** так.
- **Чи вдалося виконати всі завдання:** так, усі завдання :star:. Додаткове завдання з Coverage виконано частково: покриття рахується у Workflow, але звіт не відправляється на codecov.io.
- **Чи виникли складності:** Workflow-файли мають лежати саме в `.github/workflows` у корені репозиторію, тому для запуску тестів і програми з папок `lab07` / `lab08` треба переходити в них через `cd`. Також треба уважно стежити за відступами в YAML.
- **Feedback:** зручно, що тести тепер запускаються автоматично після кожного push, і результат одразу видно за бейджем.
- **Suggestions:** додати приклад Workflow, який запускає тести на кількох версіях Python через `strategy.matrix`.
