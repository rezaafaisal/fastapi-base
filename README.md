# FastAPI Base Template

Starter template untuk proyek FastAPI dengan arsitektur berlapis yang proper. Copy, sesuaikan, langsung pakai.

## Stack

- **FastAPI** — web framework
- **SQLAlchemy 2.x** (sync) — ORM
- **Alembic** — migrasi database
- **PostgreSQL** — database utama
- **Pydantic v2** + **pydantic-settings** — validasi & konfigurasi
- **python-jose** + **bcrypt** — JWT auth
- **Celery** + **Redis** — background jobs (opsional)
- **Sentry / GlitchTip** — monitoring error (opsional)

---

## Struktur Proyek

```
fastapi-base/
├── main.py                          # Entry point (thin: setup + router registration)
├── requirements.txt
├── .env.example
├── Dockerfile
├── docker-compose.yml
├── alembic.ini
│
├── alembic/
│   └── versions/                    # File migrasi DB
│
└── app/
    ├── core/
    │   ├── config.py                # Settings via pydantic-settings (.env)
    │   ├── security.py              # JWT create/decode, bcrypt hash/verify
    │   ├── exceptions.py            # CustomException hierarchy
    │   ├── exception_handlers.py    # Global exception handlers + register_exception_handlers()
    │   ├── lifespan.py              # App startup/shutdown (asynccontextmanager)
    │   └── monitoring.py            # Sentry/GlitchTip setup (aktif jika GLITCHTIP_DSN di-set)
    │
    ├── db/
    │   └── session.py               # SQLAlchemy engine, SessionLocal, get_db()
    │
    ├── models/
    │   ├── base.py                  # Base, TimestampMixin, SoftDeleteMixin
    │   ├── user.py
    │   └── __init__.py              # Register semua model (dibutuhkan Alembic)
    │
    ├── schemas/
    │   ├── response.py              # SuccessResponse[T], ErrorResponse
    │   ├── pagination.py            # PaginatedResponse[T], PaginationMeta
    │   ├── auth.py                  # LoginRequest, RegisterRequest, TokenWithUser, TokenRefresh, dll
    │   └── user.py                  # UserCreate, UserUpdate, UserResponse
    │
    ├── enums/
    │   └── base.py                  # BaseEnum(str, Enum), StatusEnum
    │
    ├── repositories/
    │   ├── base_repository.py       # Generic CRUD + filter + paginate
    │   └── user_repository.py
    │
    ├── services/
    │   ├── base_service.py          # Generic service layer
    │   └── user_service.py
    │
    ├── api/
    │   ├── __init__.py              # Kumpulkan v1 (dan v2, dst)
    │   └── v1/
    │       ├── __init__.py          # Kumpulkan auth + semua role, prefix /v1
    │       ├── auth/                # prefix /auth
    │       │   ├── login.py         # POST /login
    │       │   ├── register.py      # POST /register
    │       │   ├── refresh.py       # POST /refresh
    │       │   ├── check.py         # POST /check-token
    │       │   └── verify_email.py  # POST /verify-email
    │       ├── role_1/              # prefix /role_1
    │       │   └── feature_1.py
    │       ├── role_2/              # prefix /role_2
    │       │   └── feature_1.py
    │       └── websocket/           # Dimount terpisah di /ws
    │
    ├── dependencies/
    │   ├── db.py                    # DatabaseDep
    │   ├── auth.py                  # CurrentUserDep, RequireSuperuserDep
    │   └── services.py              # UserServiceDep
    │
    ├── jobs/                        # Celery (opsional)
    │   ├── celery_app.py            # Celery factory + beat schedule
    │   └── example_job.py
    │
    └── utils/                       # Helper functions
```

---

## Quickstart

### 1. Clone & install

```bash
cp .env.example .env
# Edit .env sesuai kebutuhan

python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 2. Jalankan database

```bash
docker compose up db -d
```

### 3. Migrasi

```bash
alembic upgrade head
```

### 4. Jalankan server

```bash
python main.py
# atau
uvicorn main:app --reload
```

API tersedia di `http://localhost:8000`  
Swagger UI di `http://localhost:8000/docs`

---

## Docker

PostgreSQL dan Redis tidak diinclude di docker-compose — cukup set `DATABASE_URL` dan `CELERY_BROKER_URL` di `.env` yang mengarah ke instance masing-masing.

```bash
# Jalankan API
docker compose up

# Dengan Celery worker & beat
docker compose --profile celery up
```

---

## API Endpoints

| Method | Path | Auth | Keterangan |
|--------|------|------|------------|
| POST | `/api/v1/auth/register` | — | Daftar user baru |
| POST | `/api/v1/auth/login` | — | Login, dapat access + refresh token |
| POST | `/api/v1/auth/refresh` | — | Refresh access token |
| POST | `/api/v1/auth/check-token` | — | Validasi token |
| POST | `/api/v1/auth/verify-email` | — | Verifikasi email (stub) |
| WS | `/ws?token=...` | Bearer | WebSocket echo |

### Response format

Semua response menggunakan envelope yang konsisten:

```json
// Success
{ "code": 200, "message": "Success", "data": { ... } }

// Paginated
{ "data": [...], "meta": { "page": 1, "page_size": 20, "total": 100, "total_pages": 5 } }

// Error
{ "code": 404, "message": "Resource not found", "details": null }
```

---

## Arsitektur

### Alur data (top-down)

```
Endpoint → Service → Repository → Model
```

- **Endpoint** — hanya HTTP concern. Panggil service, return `SuccessResponse`.
- **Service** — semua business logic. Raise `CustomException` (bukan `HTTPException`).
- **Repository** — semua query DB. Extend `BaseRepository[Model]`.
- **Model** — SQLAlchemy ORM saja.

### Exception hierarchy

```python
CustomException
├── BadRequestException       # 400
├── UnauthorizedException     # 401
├── ForbiddenException        # 403
├── NotFoundException         # 404
├── ConflictException         # 409
├── UnprocessableException    # 422
└── InternalServerException   # 500
```

### Dependency injection

Semua `Depends()` dibungkus sebagai `Annotated` type alias:

```python
def list_users(
    _: RequireSuperuserDep,
    user_service: UserServiceDep,
):
    ...
```

---

## Menambah Role Baru

```bash
mkdir app/api/v1/new_role
touch app/api/v1/new_role/__init__.py
touch app/api/v1/new_role/feature_1.py
```

`app/api/v1/new_role/__init__.py`:
```python
from fastapi import APIRouter
router = APIRouter(prefix="/new_role")
```

Daftarkan di `app/api/v1/__init__.py`:
```python
from app.api.v1.new_role import router as new_role_router
router.include_router(new_role_router)
```

---

## Menambah Domain Baru

Contoh menambah domain `Product`:

```bash
touch app/models/product.py
touch app/schemas/product.py
touch app/repositories/product_repository.py
touch app/services/product_service.py
touch app/api/v1/role_1/products.py
```

Kemudian:
- Daftarkan model di `app/models/__init__.py`
- Tambah service dep di `app/dependencies/services.py`
- Daftarkan router di `app/api/v1/<role>/__init__.py`
- Buat migrasi: `alembic revision --autogenerate -m "add products"`

---

## BaseRepository — Filter Syntax

```python
repo.get_all_by_filters({
    "status": "active",               # equal
    "price__gte": 50000,              # >=
    "name__ilike": "baju",            # ILIKE (case-insensitive)
    "category_id__in": [1, 2, 3],     # IN
    "deleted_at__is_null": True,      # IS NULL
    "created_at__between": [start, end],
    "category.name": "Elektronik",    # relasi (auto-join)
})

# Paginate dengan search
service.paginate(
    filters={"is_active": True},
    search="keyword",
    search_fields=["name", "description", "category.name"],
    page=1,
    page_size=20,
    order_by="created_at",
    order_desc=True,
)
```

Operator yang tersedia: `eq` `ne` `gt` `gte` `lt` `lte` `like` `ilike` `in` `not_in` `is_null` `is_not_null` `between`

---

## Celery (Background Jobs)

### Buat job baru

```python
# app/jobs/my_job.py
from app.jobs.celery_app import celery_app

@celery_app.task(bind=True, name="app.jobs.my_job.process", max_retries=3)
def process_something(self, item_id: int):
    ...
```

Daftarkan di `include` list pada `app/jobs/celery_app.py`, lalu dispatch:

```python
from app.jobs.my_job import process_something

process_something.delay(item_id=1)
process_something.apply_async(args=[1], countdown=30)
```

### Jalankan worker

```bash
celery -A app.jobs.celery_app worker --loglevel=info

# Dengan beat (periodic tasks)
celery -A app.jobs.celery_app beat --loglevel=info
```

---

## Enums

```python
# app/enums/my_enum.py
from app.enums.base import BaseEnum

class OrderStatusEnum(BaseEnum):
    PENDING = "pending"
    PAID = "paid"
    SHIPPED = "shipped"
    DONE = "done"

# Penggunaan di model
status: Mapped[str] = mapped_column(String(50), default=OrderStatusEnum.PENDING)

# Penggunaan di schema
status: OrderStatusEnum = OrderStatusEnum.PENDING
```

---

## Testing

```bash
pytest
pytest -v                    # verbose
pytest tests/test_users.py   # file tertentu
```

Test menggunakan SQLite in-memory dengan transaction rollback per test (isolasi penuh).

---

## Konfigurasi (.env)

| Key | Default | Keterangan |
|-----|---------|------------|
| `PROJECT_NAME` | `FastAPI Base` | Nama tampil di Swagger |
| `DATABASE_URL` | `postgresql://...` | PostgreSQL connection string |
| `SECRET_KEY` | — | JWT signing key (wajib diganti) |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | `30` | |
| `REFRESH_TOKEN_EXPIRE_DAYS` | `7` | |
| `ALLOWED_ORIGINS` | `["http://localhost:3000", ...]` | CORS origins |
| `USE_CELERY` | `false` | Aktifkan Celery |
| `CELERY_BROKER_URL` | `redis://localhost:6379/0` | |
| `CELERY_RESULT_BACKEND` | `redis://localhost:6379/0` | |
| `TIMEZONE` | `Asia/Jakarta` | Timezone untuk Celery beat |
| `ENVIRONMENT` | `development` | Dipakai Sentry/GlitchTip |
| `GLITCHTIP_DSN` | — | DSN monitoring (opsional) |
