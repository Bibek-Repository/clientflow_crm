
from datetime import date

from pydantic import BaseModel, ConfigDict, Field


class TaskCreate(BaseModel):
    title: str = Field(min_length=2, max_length=150)
    description: str | None = Field(default=None, max_length=500)
    due_date: date
    status: str = "Pending"
    lead_id: int | None = None


class TaskUpdate(BaseModel):
    title: str = Field(min_length=2, max_length=150)
    description: str | None = Field(default=None, max_length=500)
    due_date: date
    status: str
    lead_id: int | None = None


class TaskResponse(BaseModel):
    id: int
    title: str
    description: str | None
    due_date: date
    status: str
    lead_id: int | None

    model_config = ConfigDict(from_attributes=True)
