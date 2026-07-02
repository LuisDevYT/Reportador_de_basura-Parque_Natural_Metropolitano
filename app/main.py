from __future__ import annotations

import datetime as dt
import os
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Annotated
from uuid import uuid4

from fastapi import Depends, FastAPI, File, Form, HTTPException, Query, Request, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from geoalchemy2.elements import WKTElement
from sqlalchemy import Select, func, select
from sqlalchemy.orm import Session

from app.db import get_db, init_db
from app.models import QuantityLevel, Report, WasteType
from app.schemas import ReportOut, ReportStats
from app.services.geospatial import (
    build_hotspots,
    is_inside_pnm,
    park_boundary_geojson,
    validate_coordinates,
)

UPLOAD_DIR = Path(os.getenv("UPLOAD_DIR", "uploads"))
STATIC_DIR = Path(__file__).parent / "static"
ALLOWED_WASTE_TYPES = {item.value for item in WasteType}
ALLOWED_QUANTITIES = {item.value for item in QuantityLevel}


@asynccontextmanager
async def lifespan(_: FastAPI):
    UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
    init_db()
    yield


app = FastAPI(
    title="Monitoreo ciudadano de residuos solidos - PNM",
    description="API para registrar y analizar reportes ciudadanos de residuos solidos.",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.mount("/uploads", StaticFiles(directory=UPLOAD_DIR), name="uploads")
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


@app.get("/", include_in_schema=False)
def mobile_app() -> FileResponse:
    return FileResponse(STATIC_DIR / "index.html")


@app.get("/dashboard", include_in_schema=False)
def dashboard_app() -> FileResponse:
    return FileResponse(STATIC_DIR / "dashboard.html")


@app.get("/api/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/api/reports", response_model=ReportOut, status_code=201)
async def create_report(
    request: Request,
    waste_type: Annotated[str, Form()],
    quantity: Annotated[str, Form()],
    latitude: Annotated[float, Form()],
    longitude: Annotated[float, Form()],
    comment: Annotated[str | None, Form()] = None,
    photo: Annotated[UploadFile | None, File()] = None,
    db: Session = Depends(get_db),
) -> ReportOut:
    if waste_type not in ALLOWED_WASTE_TYPES:
        raise HTTPException(status_code=400, detail="Tipo de residuo no valido.")
    if quantity not in ALLOWED_QUANTITIES:
        raise HTTPException(status_code=400, detail="Cantidad no valida.")

    try:
        validate_coordinates(latitude, longitude)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    photo_path = await _save_photo(photo) if photo else None
    report = Report(
        waste_type=waste_type,
        quantity=quantity,
        comment=comment.strip() if comment and comment.strip() else None,
        photo_path=photo_path,
        location=WKTElement(f"POINT({longitude} {latitude})", srid=4326),
        in_park=is_inside_pnm(latitude, longitude),
    )
    db.add(report)
    db.commit()
    db.refresh(report)

    return ReportOut(
        id=report.id,
        created_at=report.created_at,
        waste_type=report.waste_type,
        quantity=report.quantity,
        comment=report.comment,
        photo_url=_photo_url(request, photo_path),
        latitude=latitude,
        longitude=longitude,
        in_park=report.in_park,
    )


@app.get("/api/reports", response_model=list[ReportOut])
def list_reports(
    request: Request,
    waste_type: Annotated[list[str] | None, Query()] = None,
    quantity: Annotated[list[str] | None, Query()] = None,
    date_from: dt.date | None = None,
    date_to: dt.date | None = None,
    in_park: bool | None = None,
    limit: int = Query(default=500, ge=1, le=5000),
    db: Session = Depends(get_db),
) -> list[ReportOut]:
    stmt = _report_select().order_by(Report.created_at.desc()).limit(limit)
    stmt = _apply_filters(stmt, waste_type, quantity, date_from, date_to, in_park)

    rows = db.execute(stmt).mappings().all()
    return [_row_to_report(row, request) for row in rows]


@app.get("/api/stats", response_model=ReportStats)
def report_stats(db: Session = Depends(get_db)) -> ReportStats:
    total_reports = db.scalar(select(func.count()).select_from(Report)) or 0
    in_park_reports = db.scalar(
        select(func.count()).select_from(Report).where(Report.in_park.is_(True))
    ) or 0

    today = dt.datetime.now(dt.UTC).date()
    today_start = dt.datetime.combine(today, dt.time.min, tzinfo=dt.UTC)
    today_end = today_start + dt.timedelta(days=1)
    reports_today = db.scalar(
        select(func.count())
        .select_from(Report)
        .where(Report.created_at >= today_start, Report.created_at < today_end)
    ) or 0

    by_waste_type = dict(
        db.execute(
            select(Report.waste_type, func.count())
            .group_by(Report.waste_type)
            .order_by(func.count().desc())
        ).all()
    )
    by_quantity = dict(
        db.execute(
            select(Report.quantity, func.count())
            .group_by(Report.quantity)
            .order_by(func.count().desc())
        ).all()
    )
    by_day = {
        str(day): count
        for day, count in db.execute(
            select(func.date(Report.created_at), func.count())
            .group_by(func.date(Report.created_at))
            .order_by(func.date(Report.created_at))
        ).all()
    }
    last_report_at = db.scalar(select(func.max(Report.created_at)))
    top_waste_type = next(iter(by_waste_type), None)

    return ReportStats(
        total_reports=total_reports,
        reports_today=reports_today,
        in_park_reports=in_park_reports,
        top_waste_type=top_waste_type,
        by_waste_type=by_waste_type,
        by_quantity=by_quantity,
        by_day=by_day,
        last_report_at=last_report_at,
    )


@app.get("/api/hotspots")
def hotspots(db: Session = Depends(get_db)) -> dict[str, list[dict]]:
    rows = db.execute(_report_select()).mappings().all()
    points = [
        {
            "latitude": row["latitude"],
            "longitude": row["longitude"],
            "waste_type": row["waste_type"],
        }
        for row in rows
    ]
    return {"hotspots": build_hotspots(points)}


@app.get("/api/park-boundary")
def park_boundary() -> dict:
    return park_boundary_geojson()


def _report_select() -> Select:
    return select(
        Report.id,
        Report.created_at,
        Report.waste_type,
        Report.quantity,
        Report.comment,
        Report.photo_path,
        Report.in_park,
        func.ST_Y(Report.location).label("latitude"),
        func.ST_X(Report.location).label("longitude"),
    )


def _apply_filters(
    stmt: Select,
    waste_type: list[str] | None,
    quantity: list[str] | None,
    date_from: dt.date | None,
    date_to: dt.date | None,
    in_park: bool | None,
) -> Select:
    if waste_type:
        stmt = stmt.where(Report.waste_type.in_(waste_type))
    if quantity:
        stmt = stmt.where(Report.quantity.in_(quantity))
    if date_from:
        start = dt.datetime.combine(date_from, dt.time.min, tzinfo=dt.UTC)
        stmt = stmt.where(Report.created_at >= start)
    if date_to:
        end = dt.datetime.combine(date_to + dt.timedelta(days=1), dt.time.min, tzinfo=dt.UTC)
        stmt = stmt.where(Report.created_at < end)
    if in_park is not None:
        stmt = stmt.where(Report.in_park.is_(in_park))
    return stmt


def _row_to_report(row, request: Request) -> ReportOut:
    return ReportOut(
        id=row["id"],
        created_at=row["created_at"],
        waste_type=row["waste_type"],
        quantity=row["quantity"],
        comment=row["comment"],
        photo_url=_photo_url(request, row["photo_path"]),
        latitude=row["latitude"],
        longitude=row["longitude"],
        in_park=row["in_park"],
    )


async def _save_photo(photo: UploadFile) -> str:
    if photo.content_type and not photo.content_type.startswith("image/"):
        raise HTTPException(status_code=400, detail="El archivo debe ser una imagen.")

    suffix = Path(photo.filename or "foto.jpg").suffix.lower()
    if suffix not in {".jpg", ".jpeg", ".png", ".webp", ".heic"}:
        suffix = ".jpg"

    filename = f"{uuid4().hex}{suffix}"
    destination = UPLOAD_DIR / filename
    content = await photo.read()
    if len(content) > 8 * 1024 * 1024:
        raise HTTPException(status_code=400, detail="La imagen no debe superar 8 MB.")
    destination.write_bytes(content)
    return filename


def _photo_url(request: Request, photo_path: str | None) -> str | None:
    if not photo_path:
        return None
    base_url = os.getenv("PUBLIC_BASE_URL") or str(request.base_url).rstrip("/")
    return f"{base_url.rstrip('/')}/uploads/{Path(photo_path).name}"
