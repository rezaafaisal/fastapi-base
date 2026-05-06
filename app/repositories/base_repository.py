from datetime import datetime, timezone
from enum import Enum
from sqlalchemy import Enum as SQLEnum
from typing import Type, TypeVar, Generic, List, Optional, Dict, Any, Mapping, Literal
from sqlalchemy.orm import Session, RelationshipProperty
from sqlalchemy import and_, or_, desc, asc, String

ModelType = TypeVar("ModelType")


class BaseRepository(Generic[ModelType]):
    model: Type[ModelType]

    def __init__(self, db: Session, model: Type[ModelType]):
        self.db = db
        self.model = model

    def _value(self, v: Any) -> Any:
        if isinstance(v, Enum):
            return v.value
        return v

    def _apply_filters(self, query, filters: dict, joined_relations: set | None = None):
        """
        Filter dict syntax:
            "field": value                   # eq
            "field__gte": 18                 # operators: eq ne gt gte lt lte like ilike in not_in is_null is_not_null between
            "relation.field": value          # auto-join relation
            "relation.field__in": [1, 2]     # relation field + operator
        """
        if joined_relations is None:
            joined_relations = set()

        for key, value in filters.items():
            if "__" in key:
                field_part, operator = key.split("__", 1)
            else:
                field_part, operator = key, "eq"

            if "." in field_part:
                relation_name, related_field = field_part.split(".", maxsplit=1)

                if not hasattr(self.model, relation_name):
                    continue

                mapper = self.model.__mapper__
                if relation_name not in mapper.relationships:
                    continue

                rel = mapper.relationships[relation_name]
                related_model = rel.mapper.class_

                if not hasattr(related_model, related_field):
                    continue

                if relation_name not in joined_relations:
                    query = query.join(getattr(self.model, relation_name))
                    joined_relations.add(relation_name)

                column = getattr(related_model, related_field)
            else:
                field = field_part
                if not hasattr(self.model, field):
                    continue
                column = getattr(self.model, field)

            if operator == "eq":
                query = query.filter(column == value)
            elif operator == "ne":
                query = query.filter(column != value)
            elif operator == "gt":
                query = query.filter(column > value)
            elif operator == "gte":
                query = query.filter(column >= value)
            elif operator == "lt":
                query = query.filter(column < value)
            elif operator == "lte":
                query = query.filter(column <= value)
            elif operator == "like":
                query = query.filter(column.like(f"%{value}%"))
            elif operator == "ilike":
                query = query.filter(column.ilike(f"%{value}%"))
            elif operator == "in":
                query = query.filter(column.in_(value))
            elif operator == "not_in":
                query = query.filter(column.not_in(value))
            elif operator == "is_null" and value:
                query = query.filter(column.is_(None))
            elif operator == "is_not_null" and value:
                query = query.filter(column.isnot(None))
            elif operator == "between":
                if isinstance(value, (list, tuple)) and len(value) == 2:
                    start, end = value
                    query = query.filter(column.between(start, end))

        return query

    def _normalize(self, data: Mapping[str, Any]) -> dict:
        normalized = {}
        for key, value in data.items():
            column = getattr(self.model, key, None)
            normalized_value = value
            if isinstance(value, Enum):
                if column is not None and isinstance(column.property.columns[0].type, SQLEnum):
                    normalized_value = value
                else:
                    normalized_value = value.value
            normalized[key] = normalized_value
        return normalized

    # ─── Create ─────────────────────────────────────────────────────────────

    def create(self, obj: ModelType) -> ModelType:
        self.db.add(obj)
        self.db.commit()
        self.db.refresh(obj)
        return obj

    def create_from_dict(self, data: Mapping[str, Any]) -> ModelType:
        obj = self.model(**self._normalize(data))
        self.db.add(obj)
        self.db.commit()
        self.db.refresh(obj)
        return obj

    def create_many(self, objs: List[ModelType]) -> List[ModelType]:
        self.db.add_all(objs)
        self.db.commit()
        for obj in objs:
            self.db.refresh(obj)
        return objs

    def create_many_from_dict(self, datas: List[Mapping[str, Any]]) -> List[ModelType]:
        objs = [self.model(**self._normalize(data)) for data in datas]
        self.db.add_all(objs)
        self.db.commit()
        for obj in objs:
            self.db.refresh(obj)
        return objs

    # ─── Read ────────────────────────────────────────────────────────────────

    def get_by_id(self, id: int) -> Optional[ModelType]:
        return self.db.query(self.model).filter(self.model.id == id).first()

    def get_by_ids(self, ids: List[int]) -> List[ModelType]:
        return self.db.query(self.model).filter(self.model.id.in_(ids)).all()

    def get_all(self, skip: int = 0, limit: int = 100) -> List[ModelType]:
        return self.db.query(self.model).offset(skip).limit(limit).all()

    def get_by_field(self, field: str, value: Any) -> Optional[ModelType]:
        return (
            self.db.query(self.model)
            .filter(getattr(self.model, field) == value)
            .order_by(desc(self.model.created_at))
            .first()
        )

    def get_all_by_field(self, field: str, value: Any) -> List[ModelType]:
        return (
            self.db.query(self.model)
            .filter(getattr(self.model, field) == value)
            .all()
        )

    def get_latest_by_field(self, field: str, value: Any) -> Optional[ModelType]:
        return (
            self.db.query(self.model)
            .filter(getattr(self.model, field) == value)
            .order_by(desc(self.model.created_at))
            .first()
        )

    def filter_by(self, **kwargs) -> List[ModelType]:
        query = self.db.query(self.model)
        for key, value in kwargs.items():
            if hasattr(self.model, key):
                query = query.filter(getattr(self.model, key) == value)
        return query.all()

    def get_by_filters(self, filters: dict) -> Optional[ModelType]:
        return self.db.query(self.model).filter_by(**filters).first()

    def get_all_by_filters(self, filters: dict) -> List[ModelType]:
        query = self.db.query(self.model)
        query = self._apply_filters(query, filters)
        return query.all()

    def get_top_with_filters_and_sort(
        self,
        filters: dict | None = None,
        sort_by: str = "id",
        sort_type: str = "asc",
    ) -> Optional[ModelType]:
        query = self.db.query(self.model)
        if filters:
            query = self._apply_filters(query, filters)
        column = getattr(self.model, sort_by)
        query = query.order_by(column.asc() if sort_type == "asc" else column.desc())
        return query.first()

    # ─── Update ──────────────────────────────────────────────────────────────

    def update(self, id: int, data: Dict[str, Any]) -> Optional[ModelType]:
        obj = self.get_by_id(id)
        if not obj:
            return None
        normalized = self._normalize(data)
        for key, value in normalized.items():
            if hasattr(obj, key):
                setattr(obj, key, value)
        try:
            self.db.commit()
            self.db.refresh(obj)
            return obj
        except Exception:
            self.db.rollback()
            raise

    def update_many(self, ids: List[int], data: Dict[str, Any]) -> int:
        data["updated_at"] = datetime.now(timezone.utc)
        count = (
            self.db.query(self.model)
            .filter(self.model.id.in_(ids))
            .update(data, synchronize_session=False)
        )
        self.db.commit()
        return count

    def bulk_update_by_filters(self, filters: dict, data: dict) -> int:
        data["updated_at"] = datetime.now(timezone.utc)
        count = self.db.query(self.model).filter_by(**filters).update(data)
        self.db.commit()
        return count

    def update_by_obj(self, obj: ModelType) -> ModelType:
        self.db.merge(obj)
        self.db.commit()
        self.db.refresh(obj)
        return obj

    # ─── Delete ──────────────────────────────────────────────────────────────

    def delete(self, id: int) -> bool:
        obj = self.get_by_id(id)
        if not obj:
            return False
        self.db.delete(obj)
        self.db.commit()
        return True

    def delete_many(self, ids: List[int]) -> int:
        count = (
            self.db.query(self.model)
            .filter(self.model.id.in_(ids))
            .delete(synchronize_session=False)
        )
        self.db.commit()
        return count

    # ─── Aggregation ─────────────────────────────────────────────────────────

    def count(self, *, exclude_id: int | None = None, extra_filters=None, **filters) -> int:
        query = self.db.query(self.model)
        for key, value in filters.items():
            if hasattr(self.model, key):
                query = query.filter(getattr(self.model, key) == value)
        if exclude_id is not None and hasattr(self.model, "id"):
            query = query.filter(self.model.id != exclude_id)
        if extra_filters:
            query = query.filter(and_(*extra_filters))
        return query.count()

    def exists(self, id: int) -> bool:
        return self.db.query(
            self.db.query(self.model).filter(self.model.id == id).exists()
        ).scalar()

    def exists_by_field(self, field: str, value: Any) -> bool:
        if not hasattr(self.model, field):
            return False
        return self.db.query(
            self.db.query(self.model).filter(getattr(self.model, field) == value).exists()
        ).scalar()

    # ─── Paginate ────────────────────────────────────────────────────────────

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
    ) -> tuple[list, int]:
        query = self.db.query(self.model)

        if filters:
            query = self._apply_filters(query, filters)

        if extra_conditions:
            for condition in extra_conditions:
                query = query.filter(condition)

        joined_relations: set = set()

        if search and search_fields:
            search_conditions = []
            for field in search_fields:
                if "." not in field:
                    if hasattr(self.model, field):
                        column = getattr(self.model, field)
                        search_conditions.append(column.ilike(f"%{search}%"))
                else:
                    relation_name, related_field = field.split(".", maxsplit=1)
                    if not hasattr(self.model, relation_name):
                        continue
                    mapper = self.model.__mapper__
                    if relation_name not in mapper.relationships:
                        continue
                    relationship: RelationshipProperty = mapper.relationships[relation_name]
                    related_model = relationship.mapper.class_
                    if not hasattr(related_model, related_field):
                        continue
                    if relation_name not in joined_relations:
                        query = query.outerjoin(getattr(self.model, relation_name))
                        joined_relations.add(relation_name)
                    related_column = getattr(related_model, related_field)
                    search_conditions.append(related_column.ilike(f"%{search}%"))

            if search_conditions:
                query = query.filter(or_(*search_conditions))

        total = query.distinct().count()

        if order_by:
            if "." in order_by:
                relation_name, related_field = order_by.split(".", maxsplit=1)
                if (
                    hasattr(self.model, relation_name)
                    and relation_name in self.model.__mapper__.relationships
                ):
                    relationship = self.model.__mapper__.relationships[relation_name]
                    related_model = relationship.mapper.class_
                    if hasattr(related_model, related_field):
                        if relation_name not in joined_relations:
                            query = query.outerjoin(getattr(self.model, relation_name))
                        column = getattr(related_model, related_field)
                        query = query.order_by(column.desc() if order_desc else column.asc())
            elif hasattr(self.model, order_by):
                column = getattr(self.model, order_by)
                query = query.order_by(column.desc() if order_desc else column.asc())

        items = query.distinct().offset((page - 1) * page_size).limit(page_size).all()
        return items, total
