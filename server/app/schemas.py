from uuid import UUID
from pydantic import BaseModel, ConfigDict, Field, field_validator
from datetime import datetime

class UsernameNormalized(BaseModel):
    @field_validator("username", mode="before", check_fields=False)
    @classmethod
    def normalize(cls, v: str) -> str:
        return v.strip().lower() if isinstance(v, str) else v

class LoginRequest(UsernameNormalized):
    username: str
    password: str 

class SignupRequest(UsernameNormalized):
    username: str = Field(min_length=2, max_length=18, pattern=r"^[a-z0-9_]+$")
    password: str = Field(min_length=8, max_length=128)

class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    username: str
    created_at: datetime
