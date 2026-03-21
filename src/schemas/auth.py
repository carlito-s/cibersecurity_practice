from pydantic import BaseModel, Field
from typing import Annotated


class LoginRequest(BaseModel):
    username: Annotated[str, Field(min_length=1, max_length=50)]
    password: Annotated[str, Field(min_length=1, max_length=128)]


class TokenResponse(BaseModel):
    token: str
    type: str = "Bearer"