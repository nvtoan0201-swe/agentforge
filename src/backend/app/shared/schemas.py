"""Base Pydantic models shared by every module's `schemas.py`."""

from pydantic import BaseModel, ConfigDict
from pydantic.alias_generators import to_camel


class CamelModel(BaseModel):
    """JSON fields are camelCase (api-conventions.md, Section 1); attributes stay snake_case."""

    model_config = ConfigDict(alias_generator=to_camel, populate_by_name=True, from_attributes=True)


class DataResponse[T](CamelModel):
    """Envelope of a single object: {"data": ...}."""

    data: T
