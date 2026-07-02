import datetime as dt

from pydantic import BaseModel, Field


class ReportOut(BaseModel):
    id: int
    created_at: dt.datetime
    waste_type: str
    quantity: str
    comment: str | None = None
    photo_url: str | None = None
    latitude: float
    longitude: float
    in_park: bool


class ReportStats(BaseModel):
    total_reports: int
    reports_today: int
    in_park_reports: int
    top_waste_type: str | None
    by_waste_type: dict[str, int] = Field(default_factory=dict)
    by_quantity: dict[str, int] = Field(default_factory=dict)
    by_day: dict[str, int] = Field(default_factory=dict)
    last_report_at: dt.datetime | None = None
