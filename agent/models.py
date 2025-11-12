from pydantic import BaseModel, Field
from typing import Optional


class EventModel(BaseModel):
    """Schema for calendar event creation."""
    summary: str = Field(..., description="Short title or purpose of the event.")
    start_time: str = Field(..., description="ISO 8601 datetime when the event starts.")
    end_time: str = Field(..., description="ISO 8601 datetime when the event ends.")
    description: Optional[str] = Field(None, description="Detailed info about the event.")


class TimeWindowModel(BaseModel):
    """Schema for querying calendar events between two datetimes."""
    start_time: str = Field(..., description="Start of the time window (ISO 8601).")
    end_time: str = Field(..., description="End of the time window (ISO 8601).")
