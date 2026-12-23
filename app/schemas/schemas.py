from datetime import datetime
from pydantic import BaseModel, ConfigDict, Field, field_validator

class Strict(BaseModel):
    # unknown fields (e.g. owner_id) are rejected: blocks mass assignment
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

class Register(Strict):
    model_config = ConfigDict(extra="forbid")
    username: str = Field(min_length=3, max_length=30, pattern=r"^[A-Za-z0-9_]+$")
    password: str = Field(min_length=8, max_length=128)

class NoteIn(Strict):
    title: str = Field(min_length=1, max_length=120)
    body: str = Field(default="", max_length=10_000)
    done: bool = False

class NotePatch(Strict):
    title: str | None = Field(default=None, min_length=1, max_length=120)
    body: str | None = Field(default=None, max_length=10_000)
    done: bool | None = None

    @field_validator("title", "body", "done")
    @classmethod
    def not_null(cls, v):
        if v is None:
            raise ValueError("cannot be null")
        return v

class NoteOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    title: str
    body: str
    done: bool
    created_at: datetime
