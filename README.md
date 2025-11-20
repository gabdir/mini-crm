# Mini CRM - Multi-tenant CRM System

Backend-сервис для управления контактами, сделками и задачами с поддержкой нескольких организаций (multi-tenant).

## Архитектура

Проект разделён на следующие слои:

- **`app/models/`** - ORM модели (SQLAlchemy)
- **`app/repositories/`** - Слой доступа к данным (репозитории)
- **`app/services/`** - Бизнес-логика
- **`app/schemas/`** - Pydantic схемы для валидации и сериализации
- **`app/api/v1/`** - HTTP API эндпоинты (FastAPI)
- **`app/dependencies.py`** - Зависимости для аутентификации и авторизации

### Принципы

- **Разделение ответственности**: каждый слой отвечает за свою область
- **Dependency Injection**: зависимости передаются через конструкторы
- **Async/await**: все операции с БД асинхронные
- **Type hints**: типизация для лучшей читаемости и поддержки

## Технологический стек

- **Python 3.10+**
- **FastAPI** - async веб-фреймворк
- **SQLAlchemy 2.0** - ORM с async поддержкой
- **Alembic** - миграции БД
- **PostgreSQL** - основная БД
- **JWT** - аутентификация (access/refresh токены)
- **Pydantic** - валидация данных
- **pytest** - тестирование

## Установка и запуск

### Быстрый старт

```bash
./start.sh
```

Скрипт автоматически выполнит все необходимые шаги.

### Ручная установка

#### Требования

- Python 3.13
- Docker и Docker Compose (для PostgreSQL)
- pip

#### Шаги установки

1. **Создайте виртуальное окружение:**

```bash
python3.13 -m venv venv
source venv/bin/activate  # Linux/Mac
```

2. **Установите зависимости:**

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

3. **Настройте переменные окружения:**

```bash
cp env.example .env
```

Отредактируйте `.env` файл (особенно `JWT_SECRET_KEY` для production).

4. **Запустите PostgreSQL через Docker:**

```bash
docker-compose up -d
```

5. **Примените миграции:**

```bash
alembic upgrade head
```

6. **Запустите сервер:**

```bash
python3 -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Сервер будет доступен по адресу: `http://localhost:8000`

- API документация (Swagger): `http://localhost:8000/docs`
- Health check: `http://localhost:8000/health`

Подробные инструкции см. в файле `README_START.md`

## API Эндпоинты

Все эндпоинты находятся под префиксом `/api/v1`.

### Аутентификация

- `POST /api/v1/auth/register` - Регистрация пользователя и создание первой организации
- `POST /api/v1/auth/login` - Вход в систему

### Организации

- `GET /api/v1/organizations/me` - Список организаций текущего пользователя

### Контакты

- `GET /api/v1/contacts` - Список контактов (с пагинацией и поиском)
- `POST /api/v1/contacts` - Создание контакта
- `GET /api/v1/contacts/{contact_id}` - Получение контакта
- `PATCH /api/v1/contacts/{contact_id}` - Обновление контакта
- `DELETE /api/v1/contacts/{contact_id}` - Удаление контакта

### Сделки

- `GET /api/v1/deals` - Список сделок (с фильтрами и сортировкой)
- `POST /api/v1/deals` - Создание сделки
- `GET /api/v1/deals/{deal_id}` - Получение сделки
- `PATCH /api/v1/deals/{deal_id}` - Обновление сделки

### Задачи

- `GET /api/v1/tasks` - Список задач
- `POST /api/v1/tasks` - Создание задачи
- `GET /api/v1/tasks/{task_id}` - Получение задачи
- `PATCH /api/v1/tasks/{task_id}` - Обновление задачи

### Активности (таймлайн)

- `GET /api/v1/deals/{deal_id}/activities` - Список активностей по сделке
- `POST /api/v1/deals/{deal_id}/activities` - Создание комментария

### Аналитика

- `GET /api/v1/analytics/deals/summary` - Сводка по сделкам
- `GET /api/v1/analytics/deals/funnel` - Воронка продаж

## Аутентификация

Все защищённые эндпоинты требуют:

1. **Authorization header**: `Bearer <access_token>`
2. **X-Organization-Id header**: ID организации для работы в контексте

Пример:

```bash
curl -H "Authorization: Bearer <token>" \
     -H "X-Organization-Id: 1" \
     http://localhost:8000/api/v1/contacts
```

## Роли и права доступа

### Роли

- **owner** - владелец организации (полные права)
- **admin** - администратор (полные права)
- **manager** - менеджер (управление сущностями, кроме настроек организации)
- **member** - участник (ограниченные права)

### Правила доступа

- **owner/admin**: полный доступ ко всем сущностям организации
- **manager**: может управлять всеми сущностями, кроме настроек организации
- **member**: может видеть всё, но изменять только:
  - свои контакты
  - свои сделки
  - свои задачи

## Бизнес-правила

### Сделки

1. Нельзя установить статус `won` если `amount <= 0`
2. Нельзя откатить стадию (stage) назад для роли `member` (только для admin/owner)
3. При изменении статуса/стадии автоматически создаётся запись в Activity

### Контакты

1. Нельзя удалить контакт, если у него есть активные сделки

### Задачи

1. Нельзя установить `due_date` в прошлом (минимум "сегодня")
2. Роль `member` не может создавать задачи для сделок других пользователей

## Тестирование

### Быстрый запуск тестов

```bash
./run_tests.sh
```

### Ручной запуск

```bash
# Активируйте виртуальное окружение
source venv/bin/activate

# Запустить все тесты
pytest

# Запустить тесты с подробным выводом
pytest -v

# Запустить тесты с покрытием кода
pytest --cov=app --cov-report=term-missing --cov-report=html

# Запустить конкретный тестовый файл
pytest tests/test_auth.py

# Запустить конкретный тест
pytest tests/test_auth.py::test_register
```

### Просмотр отчета о покрытии

После запуска с `--cov-report=html`:

```bash
open htmlcov/index.html  # Mac
# или
xdg-open htmlcov/index.html  # Linux
```

Тесты включают:

- **Unit-тесты** бизнес-логики (сервисы)
- **Интеграционные тесты** API (полные сценарии)
- Тесты аутентификации и авторизации
- Тесты бизнес-правил и валидаций

**Примечание**: Тесты используют in-memory SQLite базу данных и не требуют запущенного PostgreSQL.

## Миграции БД

Создание новой миграции:

```bash
alembic revision --autogenerate -m "Description"
```

Применение миграций:

```bash
alembic upgrade head
```

Откат миграции:

```bash
alembic downgrade -1
```

## Структура проекта

```
mini-crm/
├── alembic/              # Миграции БД
│   ├── versions/
│   └── env.py
├── app/
│   ├── api/              # API эндпоинты
│   │   └── v1/
│   ├── models/           # ORM модели
│   ├── repositories/      # Репозитории (доступ к данным)
│   ├── schemas/           # Pydantic схемы
│   ├── services/          # Бизнес-логика
│   ├── config.py          # Конфигурация
│   ├── database.py        # Настройка БД
│   ├── dependencies.py    # FastAPI зависимости
│   └── main.py            # Точка входа
├── tests/                 # Тесты
├── docker-compose.yml     # Docker Compose для PostgreSQL
├── requirements.txt       # Зависимости Python
├── alembic.ini           # Конфигурация Alembic
└── README.md             # Документация
```

## Примеры использования

### Регистрация и создание организации

```bash
curl -X POST http://localhost:8000/api/v1/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "email": "owner@example.com",
    "password": "StrongPassword123",
    "name": "Alice Owner",
    "organization_name": "Acme Inc"
  }'
```

### Создание контакта

```bash
curl -X POST http://localhost:8000/api/v1/contacts \
  -H "Authorization: Bearer <token>" \
  -H "X-Organization-Id: 1" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "John Doe",
    "email": "john.doe@example.com",
    "phone": "+123456789"
  }'
```

### Создание сделки

```bash
curl -X POST http://localhost:8000/api/v1/deals \
  -H "Authorization: Bearer <token>" \
  -H "X-Organization-Id: 1" \
  -H "Content-Type: application/json" \
  -d '{
    "contact_id": 1,
    "title": "Website redesign",
    "amount": 10000.0,
    "currency": "EUR"
  }'
```

## Разработка

### Code Quality

Проверка кода:

```bash
ruff check app/
mypy app/
isort check app/
```

Автоисправление:

```bash
ruff check --fix app/
isort app/
```
