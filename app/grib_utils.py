"""
Утилиты для загрузки и обработки GRIB-данных.
"""

from pathlib import Path
from datetime import datetime

import xarray as xr
import numpy as np

# Регион Центральной Азии (долгота, широта)
CENTRAL_ASIA_LON = (45.0, 95.0)
CENTRAL_ASIA_LAT = (25.0, 55.0)

# Корневая директория проекта
PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_ROOT / "data"

TEMPERATURE_FILE = DATA_DIR / "temperature.grib"
PRESSURE_FILE = DATA_DIR / "pressure.grib"


def parse_time(time_str: str) -> datetime:
    """Парсинг строки времени в формате ISO."""
    # Поддержка форматов: 2025-01-01T00:00, 2025-01-01T00:00:00
    time_str = time_str.strip()
    for fmt in ("%Y-%m-%dT%H:%M:%S", "%Y-%m-%dT%H:%M", "%Y-%m-%d %H:%M:%S", "%Y-%m-%d %H:%M"):
        try:
            return datetime.strptime(time_str, fmt)
        except ValueError:
            continue
    raise ValueError(f"Некорректный формат времени: {time_str}")


def load_grib_region(filepath: Path, time_requested: datetime, var_name: str) -> tuple[xr.Dataset, str]:
    """
    Загружает GRIB-файл, выбирает данные для Центральной Азии и указанного времени.
    
    Returns:
        (dataset, var_name): dataset с вырезанным регионом и имя переменной
    """
    ds = xr.open_dataset(filepath, engine="cfgrib")
    
    # Определяем координату времени (time или valid_time)
    time_coord = "valid_time" if "valid_time" in ds.coords else "time"
    if time_coord not in ds.coords:
        raise ValueError("В файле отсутствуют данные о времени")
    
    def _to_naive_dt(t) -> datetime:
        if hasattr(t, 'to_pydatetime'):
            dt = t.to_pydatetime()
        else:
            s = str(t).replace('Z', '').replace('+00:00', '').split('.')[0]
            dt = datetime.fromisoformat(s)
        return dt.replace(tzinfo=None) if dt.tzinfo else dt

    times = ds[time_coord].values
    req_naive = time_requested.replace(tzinfo=None) if time_requested.tzinfo else time_requested

    if isinstance(times, np.ndarray) and times.size > 1:
        # Несколько временных срезов
        time_idx = None
        for i, t in enumerate(times):
            t_dt = _to_naive_dt(t)
            if req_naive == t_dt or (req_naive.date() == t_dt.date() and req_naive.hour == t_dt.hour):
                time_idx = i
                break
        if time_idx is None:
            available = [str(t) for t in times[:5]]
            if len(times) > 5:
                available.append("...")
            raise ValueError(
                f"Запрошенное время {time_requested.isoformat()} отсутствует в данных. "
                f"Доступно: {', '.join(available)}"
            )
        ds = ds.isel({time_coord: time_idx})
    else:
        # Один временной срез
        t = times if not isinstance(times, np.ndarray) else times.flat[0]
        t_dt = _to_naive_dt(t)
        if req_naive != t_dt and not (req_naive.date() == t_dt.date() and req_naive.hour == t_dt.hour):
            raise ValueError(
                f"Запрошенное время {time_requested.isoformat()} отсутствует в данных. "
                f"Доступно: {t_dt.strftime('%Y-%m-%dT%H:%M')}"
            )
    
    # Вырезаем регион Центральной Азии
    lon_min, lon_max = CENTRAL_ASIA_LON
    lat_min, lat_max = CENTRAL_ASIA_LAT
    
    ds_region = ds.sel(
        latitude=slice(lat_max, lat_min),
        longitude=slice(lon_min, lon_max)
    )
    
    return ds_region, var_name


def get_available_times(filepath: Path) -> list[datetime]:
    """Возвращает список доступных времён в GRIB-файле."""
    ds = xr.open_dataset(filepath, engine="cfgrib")
    time_coord = "valid_time" if "valid_time" in ds.coords else "time"
    times = ds[time_coord].values
    if isinstance(times, np.ndarray) and times.size > 1:
        return [t.to_pydatetime() if hasattr(t, 'to_pydatetime') else datetime.fromisoformat(str(t).replace('Z', '')) 
                for t in times]
    t = times if not isinstance(times, np.ndarray) else times.flat[0]
    return [t.to_pydatetime() if hasattr(t, 'to_pydatetime') else datetime.fromisoformat(str(t).replace('Z', ''))]
