"""
REST API для визуализации метеоданных GRIB (температура и давление) по региону Центральной Азии.
"""

from fastapi import FastAPI, Query, HTTPException
from fastapi.responses import Response
from typing import Optional

from .grib_utils import (
    parse_time,
    load_grib_region,
    TEMPERATURE_FILE,
    PRESSURE_FILE,
)
from .visualization import create_temperature_visualization, create_pressure_visualization

app = FastAPI(
    title="GRIB Weather Data API",
    description="API для визуализации температуры и давления по региону Центральной Азии",
    version="1.0.0",
)


@app.get("/temperature", response_class=Response)
def get_temperature_visualization(
    time: Optional[str] = Query(None, description="Время в формате ISO, например: 2025-01-01T00:00")
) -> Response:
    """
    Возвращает PNG-изображение с визуализацией температуры для Центральной Азии.
    """
    if not time or not time.strip():
        raise HTTPException(status_code=400, detail="Параметр time обязателен")

    try:
        time_dt = parse_time(time)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    try:
        ds, _ = load_grib_region(TEMPERATURE_FILE, time_dt, "t")
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))

    png_bytes = create_temperature_visualization(ds)
    return Response(content=png_bytes, media_type="image/png")


@app.get("/pressure", response_class=Response)
def get_pressure_visualization(
    time: Optional[str] = Query(None, description="Время в формате ISO, например: 2025-01-01T00:00")
) -> Response:
    """
    Возвращает PNG-изображение с визуализацией давления для Центральной Азии.
    """
    if not time or not time.strip():
        raise HTTPException(status_code=400, detail="Параметр time обязателен")

    try:
        time_dt = parse_time(time)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    try:
        ds, _ = load_grib_region(PRESSURE_FILE, time_dt, "msl")
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))

    png_bytes = create_pressure_visualization(ds)
    return Response(content=png_bytes, media_type="image/png")


@app.get("/")
def root():
    """Информация о API."""
    return {
        "api": "GRIB Weather Data API",
        "endpoints": {
            "/temperature": "GET ?time=2025-01-01T00:00 — визуализация температуры (PNG)",
            "/pressure": "GET ?time=2025-01-01T00:00 — визуализация давления (PNG)",
        },
        "region": "Центральная Азия",
    }
