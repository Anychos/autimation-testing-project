# Автоматизация тестирования TaskFlow

Учебный проект для практики автоматизации тестирования приложения [TaskFlow](https://github.com/Anychos/autimation-testing-project-app). В проекте реализованы API- и UI-тесты авторизации и работы с задачами.

## Что проверяется

**API:**

- Регистрация и вход: успешные сценарии, некорректные данные, повторная регистрация и ошибки входа. После успешного входа тест проверяет данные текущего пользователя через `/api/v1/auth/me`.
- Задачи: создание, получение одной задачи и списка, изменение и удаление.
- Граничные значения названия задачи и некорректные параметры списка.
- Изоляция данных: другой пользователь не видит задачу и не может её прочитать или удалить.

**UI:** регистрация, вход, создание, изменение и удаление задачи. Сценарии задач проверяют результат после перезагрузки страницы.

Ответы проверяются с помощью Pydantic-схем и переиспользуемых проверок. Для авторизованных запросов клиент использует cookies и CSRF-токен.

## Инструменты

- **Python и pytest** — написание и запуск тестов.
- **HTTPX** — работа с API.
- **Pydantic** — схемы запросов, ответов и настроек.
- **Faker** — генерация тестовых данных.
- **Ruff** — проверка качества кода.
- **Playwright и pytest-playwright** — UI-тесты и управление браузером.
- **Allure** — результаты тестов и отчёты.
- **Swagger Coverage Tool** — отчёт о покрытии OpenAPI запросами API-клиентов.
- **Docker Compose** — запуск приложения и базы данных для тестирования.

## Подготовка к запуску

Понадобятся Python 3.12, Docker и Docker Compose. Скачайте [репозиторий приложения](https://github.com/Anychos/autimation-testing-project-app), затем в его папке выполните:

```powershell
Copy-Item .env.example .env
# Укажите локальный POSTGRES_PASSWORD в .env приложения.
docker compose up -d --build --wait
```

В корне этого репозитория создайте виртуальное окружение, установите зависимости и подготовьте настройки тестов:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m playwright install chromium
Copy-Item .env.example .env
```

В `.env` тестового проекта по умолчанию указаны адрес API `http://localhost:8000` и таймаут 10 секунд. При необходимости измените `HTTP_CLIENT.BASE_URL` и `HTTP_CLIENT.TIMEOUT`.

UI-тесты по умолчанию открывают `http://localhost:5173`. Для другого адреса frontend передайте `--base-url`, например `--base-url=http://localhost:15173`, а адрес API укажите в настройках тестов. Используйте одинаковое имя хоста для frontend и API, чтобы браузер получил cookie авторизации; адреса должны быть разрешены в `ALLOWED_ORIGINS` приложения. Для UI-тестов нужны frontend и backend, для API-тестов достаточно backend.

## Покрытие OpenAPI

Swagger Coverage Tool собирает данные запросов API-клиентов. Для отчёта запустите тестовое приложение с OpenAPI по адресу из `swagger_coverage_config.yaml`, затем выполните из корня проекта:

```powershell
.\.venv\Scripts\swagger-coverage-tool.exe clear-results
.\.venv\Scripts\python.exe -m pytest tests/api
.\.venv\Scripts\swagger-coverage-tool.exe save-report
```

Откройте `swagger-coverage-report.html` в браузере. Машиночитаемый отчёт сохраняется в `swagger-coverage-report.json`, история — в `swagger-coverage-history.json`. `clear-results` удаляет JSON-файлы из `coverage-results`, чтобы отчёт содержал результаты текущего запуска. Подготовительные запросы и очистка через API-клиенты также учитываются. Для другого адреса API измените `swagger_url` в конфигурации или задайте путь к отдельной конфигурации через `SWAGGER_COVERAGE_CONFIG_FILE_YAML`.

## Запуск тестов

Команды выполняются из корня тестового проекта при запущенном тестовом приложении:

```powershell
# Все тесты
.\.venv\Scripts\python.exe -m pytest

# Только API или UI
.\.venv\Scripts\python.exe -m pytest tests/api
.\.venv\Scripts\python.exe -m pytest tests/ui

# Smoke- и регрессионные тесты
.\.venv\Scripts\python.exe -m pytest -m smoke
.\.venv\Scripts\python.exe -m pytest -m regression

# Отдельные модули
.\.venv\Scripts\python.exe -m pytest tests/api/test_auth.py
.\.venv\Scripts\python.exe -m pytest tests/api/test_tasks.py
.\.venv\Scripts\python.exe -m pytest tests/ui/test_auth.py
.\.venv\Scripts\python.exe -m pytest tests/ui/test_tasks.py
```

Тесты и фикстуры регистрируют пользователей. Созданные через фикстуры задачи и задачи, ID которых зарегистрирован для очистки, удаляются после тестов; если тест уже удалил задачу, очистка учитывает ответ `TASK_NOT_FOUND`. Пользователи автоматически не удаляются, поэтому используйте тестовое окружение.

## Отчёты и артефакты

По настройкам `pytest.ini` результаты Allure записываются в `allure-results` и очищаются перед каждым запуском. Для локального просмотра установите Allure CLI и выполните `allure serve allure-results`. При падении UI-теста Playwright сохраняет скриншот и трассировку в `test-results`.

В блоке **Environment** отображаются настроенные URL backend и frontend, ОС запуска, версии Python и pytest, таймаут API и источник запуска. Для прогонов с UI-тестами также отображаются браузер и режим запуска. Pytest записывает эти данные в `environment.properties` в каталоге из `--alluredir`.

Для каждого HTTP-вызова в API-тесте Allure сохраняет **Request · cURL** с командой для Bash и **Response · HTTP** со статусом, заголовками и телом ответа. Если соединение прервалось до получения ответа, в отчёте остаётся cURL запроса. Пароли, токены и cookies заменяются на `[REDACTED]`. Для повторения авторизованного запроса подставьте данные своей тестовой сессии.

## Тесты в GitHub Actions

При push в ветки, кроме `gh-pages`, workflow получает репозиторий приложения, устанавливает Chromium, запускает frontend, backend и PostgreSQL через Docker Compose и выполняет все API- и UI-тесты. Контейнеры и их тома удаляются после запуска; при ошибке в журнал выводятся логи приложения.

Workflow формирует отчёт Allure из результатов API- и UI-тестов, включая блок **Environment** и HTTP-вложения. GitHub Pages хранит до пяти отчётов с историей. Ссылка на опубликованный отчёт добавляется в сводку запуска GitHub Actions.

## Структура проекта

```text
.github/workflows/  Запуск API- и UI-тестов и публикация отчёта в GitHub Actions
src/api/assertions/ Переиспользуемые проверки ответов API
src/api/clients/    API-клиенты и создание HTTP-клиентов
src/api/fixtures/   Подготовка пользователей, клиентов и задач, очистка задач
src/api/schemas/    Pydantic-схемы запросов и ответов
src/api/config.py   Загрузка настроек API
src/ui/components/ Компоненты страниц
src/ui/fixtures/   Фикстуры браузера и страниц
src/ui/pages/      Page Object страниц приложения
tests/api/          API-тесты авторизации и задач
tests/ui/           UI-тесты авторизации и задач
tools/              Маршруты API и UI, генерация данных, трекер OpenAPI и модули Allure
swagger_coverage_config.yaml  Настройки отчёта OpenAPI
.env.example        Пример настроек тестового проекта
conftest.py         Подключение общих фикстур pytest и запись параметров окружения Allure
pytest.ini          Настройки и маркеры pytest
requirements.txt    Зависимости проекта
```

## TODO

- [ ] Автоматизация тестирования сервиса уведомлений.
- [ ] Автоматизация тестирования мобильного приложения TaskFlow.
- [ ] Нагрузочное тестирование TaskFlow.

## Использование ИИ

При работе над проектом ИИ использовался для ревью, объяснения и написания отдельных фрагментов кода. Полученные решения я самостоятельно проверял и адаптировал к проекту.
