from pydantic import BaseModel, Field
from typing import Annotated, Optional


class LibroCreate(BaseModel):
    titulo: Annotated[str, Field(min_length=1, max_length=200)]
    autor: Annotated[str, Field(min_length=1, max_length=100)]
    anio: Annotated[Optional[int], Field(default=None, ge=1000, le=2100)]


class LibroResponse(BaseModel):
    id: int
    titulo: str
    autor: str
    anio: Optional[int]