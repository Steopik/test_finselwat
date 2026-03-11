# API для системы межведомственного обмена (Финсельват)

REST API для обмена юридически значимыми документами между Система А (внешняя организация) и Система Б (центральный реестр).

## Описание проекта

Система эмулирует работу центрального реестра (Система Б), который:
- Хранит транзакции с документами (гарантии, подтверждения, отказы)
- Проверяет целостность данных (хэш + подпись)
- Автоматически генерирует квитки о получении (тип 215)
- Предоставляет API для поиска и отправки сообщений

### Типы сообщений

| Код | Название | Отправитель | Описание |
|-----|----------|-------------|----------|
| 201 | Выдача гарантии | Система Б | Электронный документ — гарантия |
| 202 | Принятие гарантии | Система А | Подтверждение принятия |
| 203 | Отказ в принятии | Система А | Отказ с указанием причины |
| 215 | Квиток о получении | Система Б | Автоматическое подтверждение |

## Установка и запуск

### Вариант 1: Docker

```bash
docker build -t finselwat-api .
docker run -p 8000:8000 finselwat-api
```

### Вариант 2: Локально
```bash
python3 -m venv venv #или python вместо pytho3, если windows
source ./venv/bin/activate # venv\\Scripts\\activate
pip install -r requirements.txt
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

## Документация
Swagger UI: http://localhost:8000/docs
ReDoc: http://localhost:8000/redoc


## Структура проекта
```
app/
├── api/                      # HTTP-эндпоинты
│   ├── health.py             # GET /api/health
│   └── messages.py           # POST /api/messages/*
├── schemas/                  # Pydantic-модели данных
│   ├── signed_api_data.py    # Таблица 1: Конверт запроса/ответа
│   ├── transaction.py        # Таблица 2: Транзакция
│   ├── message.py            # Таблица 3: Сообщение
│   ├── guarantee_message.py  # Таблица 4: Гарантия (тип 201)
│   ├── obligation.py         # Таблица 4.1: Обязательство
│   ├── tax.py                # Таблица 4.1.1: Налоговое обязательство
│   ├── receipt_message.py    # Таблица 7: Квиток (тип 215)
│   ├── search.py             # Таблица 8: Запрос поиска
│   └── transactions_data.py  # Таблица 9: Ответ со списком
├── services/                 # Бизнес-логика
│   ├── message_service.py    # Фильтрация, валидация, квитки
│   └── receipt_service.py    # Генерация квитков
├── repository/               # Хранилище данных
│   ├── transaction_repository.py  # Класс репозитория
│   └── storage.py            # Singleton-экземпляр
├── utils/                    # Утилиты
│   ├── hash_utils.py         # Вычисление хэша (Примечание 1)
│   ├── signature_utils.py    # Эмуляция ЭЦП (Примечание 2)
│   └── base64_utils.py       # Кодирование/декодирование Base64
├── init_data.py              # Тестовые данные при старте
└── main.py                   # Точка входа FastAPI

requirements.txt              # Зависимости
Dockerfile                    # Docker-образ
README.md                     # Этот файл
.gitignore                    # Исключения для git
```

## curl-запросы для всех эндпоинтов

### Проверка доступности (Health Check)
Endpoint: GET /api/health
curl http://localhost:8000/api/health
Ожидаемый ответ: "OK"
Статус: 200 OK

### Получение исходящих сообщений
#### Вариант A: Период 2024-2025 (тестовая гарантия)
```bash
curl -X POST http://localhost:8000/api/messages/outgoing \
  -H "Content-Type: application/json" \
  -d '{
    "Data": "eyJTdGFydERhdGUiOiIyMDI0LTAxLTAxVDAwOjAwOjAwKzAwOjAwIiwiRW5kRGF0ZSI6IjIwMjUtMTItMzFUMjM6NTk6NTkrMDA6MDAiLCJMaW1pdCI6MTAsIk9mZnNldCI6MH0=",
    "Sign": "dGVzdF9zaWduYXR1cmU=",
    "SignerCert": "U1lTVEVNX0E="
  }'
```

Что в Data после декодирования
```json
{
  "StartDate": "2024-01-01T00:00:00+00:00",
  "EndDate": "2025-12-31T23:59:59+00:00",
  "Limit": 10,
  "Offset": 0
}
```

Ожидаемый ответ
```json
{
  "Data": "eyJUcmFuc2FjdGlvbnMiOiBbey4uLl19...",
  "Sign": "UxG+0pnw7DrPSJ7plXp+iBShOpdio3A4z0NKZ5xcGmM=",
  "SignerCert": "U1lTVEVNX0I="
}
```
Ожидаемый статус: 200 OK


#### Вариант B: Пустой период (нет транзакций)
```bash
curl -X POST http://localhost:8000/api/messages/outgoing \
  -H "Content-Type: application/json" \
  -d '{
    "Data": "eyJTdGFydERhdGUiOiIyMDIwLTAxLTAxVDAwOjAwOjAwKzAwOjAwIiwiRW5kRGF0ZSI6IjIwMjAtMTItMzFUMjM6NTk6NTkrMDA6MDAiLCJMaW1pdCI6MTAsIk9mZnNldCI6MH0=",
    "Sign": "dGVzdA==",
    "SignerCert": "U1lTVEVNX0E="
  }'
  ```

Ожидаемый ответ (после декодирования Data)
```json
{
  "Transactions": [],
  "Count": 0
}
```


### Отправка входящих сообщений
Endpoint: POST /api/messages/incoming

#### Вариант A: Пустой массив транзакций
```bash
curl -X POST http://localhost:8000/api/messages/incoming \
  -H "Content-Type: application/json" \
  -d '{
    "Data": "eyJUcmFuc2FjdGlvbnMiOltdLCJDb3VudCI6MH0=",
    "Sign": "dGVzdF9zaWduYXR1cmU=",
    "SignerCert": "U1lTVEVNX0E="
  }'
```

Что в Data (после декодирования)
```json
{
  "Transactions": [],
  "Count": 0
}
```

Ожидаемый ответ
```json
{
  "Data": "eyJUcmFuc2FjdGlvbnMiOiBbXSwgIkNvdW50IjogMH0=",
  "Sign": "...",
  "SignerCert": "U1lTVEVNX0I="
}
```

Ожидаемый статус: 200 OK


#### Вариант B: Неверный Base64 (ошибка 400)
```bash
curl -X POST http://localhost:8000/api/messages/incoming \
  -H "Content-Type: application/json" \
  -d '{
    "Data": "NOT_VALID_BASE64!!!",
    "Sign": "dGVzdA==",
    "SignerCert": "U1lTVEVNX0E="
  }'
```

```json
{
  "detail": "Invalid Base64 in Data: Incorrect padding"
}
```

Ожидаемый статус: 400 Bad Request

#### Вариант C: С валидной транзакцией (через скрипт)
```bash
python app/tests/test_incoming.py
```

Ожидаемый ответ
Status: 200
Receipts count: 1


## Автотесты
В проекте предусмотрен полный набор автотестов для проверки всех требований ТЗ.
```bash
python full_test.py
```
