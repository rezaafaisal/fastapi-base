from datetime import datetime, timezone
from math import ceil
from typing import TypeVar, Generic, Optional, List, Dict, Any, Mapping

from app.repositories.base_repository import BaseRepository
from app.schemas.pagination import PaginationMeta, PaginatedResponse

ModelType = TypeVar("ModelType")
RepositoryType = TypeVar("RepositoryType", bound=BaseRepository)


class BaseService(Generic[ModelType, RepositoryType]):

    def __init__(self, repository: RepositoryType):
        self.repository = repository

    # ─── Create ─────────────────────────────────────────────────────────────

    def create(self, data: Mapping[str, Any]) -> ModelType:
        return self.repository.create_from_dict(data)

    # ─── Read ────────────────────────────────────────────────────────────────

    def get_by_id(self, id: int) -> Optional[ModelType]:
        return self.repository.get_by_id(id)

    def get_by_field(self, field: str, value: Any) -> Optional[ModelType]:
        return self.repository.get_by_field(field, value)

    def get_all_by_field(self, field: str, value: Any) -> List[ModelType]:
        return self.repository.get_all_by_field(field, value)

    def get_latest_by_field(self, field: str, value: Any) -> Optional[ModelType]:
        return self.repository.get_latest_by_field(field, value)

    def get_all(self, skip: int = 0, limit: int = 100) -> List[ModelType]:
        return self.repository.get_all(skip=skip, limit=limit)

    def get_by_filters(self, filters: dict) -> Optional[ModelType]:
        return self.repository.get_by_filters(filters)

    def get_all_by_filters(self, filters: dict) -> List[ModelType]:
        return self.repository.get_all_by_filters(filters)

    # ─── Update ──────────────────────────────────────────────────────────────

    def update(self, id: int, data: Dict[str, Any]) -> Optional[ModelType]:
        return self.repository.update(id, data)

    def update_many(self, ids: List[int], data: Dict[str, Any]) -> int:
        return self.repository.update_many(ids, data)

    # ─── Delete ──────────────────────────────────────────────────────────────

    def delete(self, id: int) -> bool:
        return self.repository.delete(id)

    def soft_delete(self, id: int) -> bool:
        return self.repository.update(id, {"deleted_at": datetime.now(timezone.utc)})

    # ─── Query ───────────────────────────────────────────────────────────────

    def filter_by(self, **kwargs) -> List[ModelType]:
        return self.repository.filter_by(**kwargs)

    def count(self, *, exclude_id: int | None = None, extra_filters=None, **filters) -> int:
        return self.repository.count(
            exclude_id=exclude_id,
            extra_filters=extra_filters,
            **filters,
        )

    def exists(self, id: int) -> bool:
        return self.repository.exists(id)

    def exists_by_field(self, field: str, value: Any) -> bool:
        return self.repository.exists_by_field(field, value)

    def paginate(
        self,
        *,
        filters: dict | None = None,
        extra_conditions: list | None = None,
        search: str | None = None,
        search_fields: list[str] | None = None,
        page: int = 1,
        page_size: int = 20,
        order_by: str | None = None,
        order_desc: bool = False,
    ) -> PaginatedResponse:
        items, total = self.repository.paginate(
            filters=filters,
            extra_conditions=extra_conditions,
            search=search,
            search_fields=search_fields,
            page=page,
            page_size=page_size,
            order_by=order_by,
            order_desc=order_desc,
        )
        return PaginatedResponse(
            data=items,
            meta=PaginationMeta(
                page=page,
                page_size=page_size,
                total=total,
                total_pages=ceil(total / page_size) if total else 0,
            ),
        )

    def _to_model(self, data: Dict[str, Any]) -> ModelType:
        model_class = self.repository.model
        return model_class(**data)
