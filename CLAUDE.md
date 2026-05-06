# FastAPI Base Template

## Architecture

Strict layered architecture — top-down only:

```
HTTP Endpoint → Service → Repository → SQLAlchemy Model
```

- **Endpoints** (`app/api/v1/endpoints/`) — thin HTTP layer. No business logic. Use `SuccessResponse[T]`.
- **Services** (`app/services/`) — all business logic. Raise `CustomException` subtypes only.
- **Repositories** (`app/repositories/`) — all DB queries. Extend `BaseRepository[Model]`.
- **Models** (`app/models/`) — SQLAlchemy ORM models only.
- **Schemas** (`app/schemas/`) — Pydantic request/response models. Never mix with ORM models.
- **Enums** (`app/enums/`) — `BaseEnum(str, Enum)` subclasses.
- **Workers** (`app/workers/`) — Celery tasks (optional).

## Adding a new domain

1. `app/models/foo.py` — SQLAlchemy model extending `Base, TimestampMixin`
2. Register in `app/models/__init__.py`
3. `app/schemas/foo.py` — `FooCreate`, `FooUpdate`, `FooResponse`
4. `app/repositories/foo_repository.py` — `class FooRepository(BaseRepository[Foo])`
5. `app/services/foo_service.py` — `class FooService(BaseService[Foo, FooRepository])`
6. `app/api/v1/endpoints/foo.py` — router with `FooServiceDep`
7. Add service dep to `app/dependencies/services.py`
8. Register in `app/api/v1/router.py`
9. `alembic revision --autogenerate -m "add foo"`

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

## Celery (optional)

Enable: set `USE_CELERY=true` in `.env`.

Add task modules to `include` list in `app/workers/celery_app.py`.

Dispatch: `from app.workers.tasks.foo_task import my_task; my_task.delay(args)`

Start worker: `celery -A app.workers.celery_app worker --loglevel=info`

Docker with Celery: `docker compose --profile celery up`

## Conventions

- Never raise `HTTPException` inside services — use `CustomException` subtypes.
- All `Depends()` are wrapped as `Annotated` type aliases in `app/dependencies/`.
- Enums inherit from `BaseEnum(str, Enum)` for clean serialization.
- Add `SoftDeleteMixin` to models that need soft delete; call `service.soft_delete(id)`.
- Register all models in `app/models/__init__.py` for Alembic autogenerate.
