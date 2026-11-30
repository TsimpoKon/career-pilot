from datetime import date, datetime, timezone
from typing import Literal
from pydantic import BaseModel, Field, ConfigDict, AwareDatetime, field_validator

class Credentials(BaseModel):
    email: str = Field(min_length=3, max_length=254, pattern=r"^[^\s@]+@[^\s@]+\.[^\s@]+$")
    password: str = Field(min_length=10, max_length=128)

class ApplicationInput(BaseModel):
    company: str = Field(min_length=1, max_length=150)
    position: str = Field(min_length=1, max_length=150)
    status: Literal["Applied", "Interview", "Offer", "Rejected"]
    applied_on: date
    interview_at: AwareDatetime | None = None
    notes: str = Field(default="", max_length=10000)

class ApplicationOutput(ApplicationInput):
    model_config = ConfigDict(from_attributes=True)
    id: int
    @field_validator("interview_at", mode="before")
    @classmethod
    def restore_sqlite_timezone(cls, value):
        if isinstance(value, datetime) and value.tzinfo is None:
            return value.replace(tzinfo=timezone.utc)
        return value
