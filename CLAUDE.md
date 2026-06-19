# FastAPI Base Template

## Architecture

Strict layered architecture — top-down only:

```
HTTP Endpoint → Service → Repository → SQLAlchemy Model
```

- **Endpoints** (`app/api/v1/<role>/`) — thin HTTP layer. No business logic. Use `SuccessResponse[T]`.
- **Services** (`app/services/`) — all business logic. Raise `CustomException` subtypes only.
- **Repositories** (`app/repositories/`) — all DB queries. Extend `BaseRepository[Model]`.
- **Models** (`app/models/`) — SQLAlchemy ORM models only.
- **Schemas** (`app/schemas/`) — Pydantic request/response models. Never mix with ORM models.
- **Enums** (`app/enums/`) — `BaseEnum(str, Enum)` subclasses.
- **Jobs** (`app/jobs/`) — Celery tasks (optional).

## API structure (role-based)

```
app/api/
  __init__.py        ← collects v1 (and future v2)
  v1/
    __init__.py      ← collects auth + role routers, prefix /v1
    auth/
      __init__.py    ← prefix /auth
      login.py, register.py, refresh.py, check.py, verify_email.py
    role_1/
      __init__.py    ← prefix /role_1
      feature_1.py
    role_2/
      __init__.py    ← prefix /role_2
    websocket/
      __init__.py    ← mounted separately at /ws in main.py
```

Full route example: `POST /api/v1/auth/login`

## Adding a new domain

1. `app/models/foo.py` — SQLAlchemy model extending `Base, TimestampMixin`
2. Register in `app/models/__init__.py`
3. `app/schemas/foo.py` — `FooCreate`, `FooUpdate`, `FooResponse`
4. `app/repositories/foo_repository.py` — `class FooRepository(BaseRepository[Foo])`
5. `app/services/foo_service.py` — `class FooService(BaseService[Foo, FooRepository])`
6. `app/api/v1/<role>/foo.py` — router with `FooServiceDep`
7. Add service dep to `app/dependencies/services.py`
8. Include in `app/api/v1/<role>/__init__.py`
9. `alembic revision --autogenerate -m "add foo"`

## Adding a new role

1. `app/api/v1/new_role/__init__.py` — `router = APIRouter(prefix="/new_role")`
2. Add feature files inside the folder
3. Include in `app/api/v1/__init__.py`

## Response format

All endpoints return `SuccessResponse[T]`:
```json
{"code": 200, "message": "...", "data": {...}}
```

Errors (all from `CustomException` subtypes):
```json
{"code": 404, "message": "Resource not found", "details": null}
```

Pagination returns `PaginatedResponse[T]` — call `service.paginate(...)`.

## BaseRepository filter syntax

```python
repo.get_all_by_filters({
    "status": "active",           # eq
    "age__gte": 18,               # >=
    "name__ilike": "john",        # ILIKE
    "city__in": ["Jakarta"],      # IN
    "customer.owner_id": 1,       # relation field (auto-join)
    "created_at__between": [start, end],
})
```

## Celery / Background Jobs (optional)

Add job modules to `include` list in `app/jobs/celery_app.py`.

Dispatch: `from app.jobs.foo_job import my_task; my_task.delay(args)`

Start worker: `celery -A app.jobs.celery_app worker --loglevel=info`

Start beat:   `celery -A app.jobs.celery_app beat --loglevel=info`

Docker with Celery: `docker compose --profile celery up`

## Conventions

- Never raise `HTTPException` inside services — use `CustomException` subtypes.
- All `Depends()` are wrapped as `Annotated` type aliases in `app/dependencies/`.
- Enums inherit from `BaseEnum(str, Enum)` for clean serialization.
- Add `SoftDeleteMixin` to models that need soft delete; call `service.soft_delete(id)`.
- Register all models in `app/models/__init__.py` for Alembic autogenerate.
- Exception handlers live in `app/core/exception_handlers.py` — never register them inline in `main.py`.
- Monitoring (Sentry/GlitchTip) is initialized via `app/core/monitoring.py` — only active when `GLITCHTIP_DSN` is set.
