"""
Построение визуализаций для региона Центральной Азии.
"""

import io
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import cartopy.crs as ccrs
import cartopy.feature as cfeature
import numpy as np
import xarray as xr

from .grib_utils import CENTRAL_ASIA_LON, CENTRAL_ASIA_LAT


def _create_map_figure(title: str, data: xr.DataArray, cmap: str, label: str, 
                       vmin: float = None, vmax: float = None) -> bytes:
    """
    Создаёт карту Центральной Азии с данными и возвращает PNG в байтах.
    """
    fig, ax = plt.subplots(
        subplot_kw={"projection": ccrs.PlateCarree()},
        figsize=(10, 8),
        dpi=100
    )
    
    ax.set_extent(
        [CENTRAL_ASIA_LON[0], CENTRAL_ASIA_LON[1], CENTRAL_ASIA_LAT[0], CENTRAL_ASIA_LAT[1]],
        crs=ccrs.PlateCarree()
    )
    
    # Добавляем границы береговой линии и границы стран
    ax.add_feature(cfeature.COASTLINE, linewidth=0.8)
    ax.add_feature(cfeature.BORDERS, linestyle=':', linewidth=0.5)
    
    # Данные
    lon = data.longitude.values
    lat = data.latitude.values
    values = data.values
    
    if vmin is None:
        vmin = float(np.nanmin(values))
    if vmax is None:
        vmax = float(np.nanmax(values))
    
    mesh = ax.pcolormesh(
        lon, lat, values,
        cmap=cmap,
        vmin=vmin,
        vmax=vmax,
        transform=ccrs.PlateCarree(),
        shading='auto'
    )
    
    plt.colorbar(mesh, ax=ax, shrink=0.7, label=label)
    ax.set_title(title, fontsize=14)
    
    buf = io.BytesIO()
    plt.savefig(buf, format='png', bbox_inches='tight', dpi=100)
    plt.close(fig)
    buf.seek(0)
    return buf.getvalue()


def create_temperature_visualization(ds: xr.Dataset) -> bytes:
    """
    Создаёт PNG-визуализацию температуры для Центральной Азии.
    Температура в GRIB (ECMWF) в Кельвинах — конвертируем в °C.
    """
    t_kelvin = ds["t"]
    t_celsius = t_kelvin - 273.15
    
    return _create_map_figure(
        title="2m Air Temperature (°C) — Central Asia",
        data=t_celsius,
        cmap="RdYlBu_r",
        label="Temperature (°C)",
        vmin=-30,
        vmax=30
    )


def create_pressure_visualization(ds: xr.Dataset) -> bytes:
    """
    Создаёт PNG-визуализацию давления для Центральной Азии.
    Давление в GRIB в Па — конвертируем в гПа (hPa).
    """
    msl_pa = ds["msl"]
    msl_hpa = msl_pa / 100.0
    
    return _create_map_figure(
        title="Mean Sea Level Pressure (hPa) — Central Asia",
        data=msl_hpa,
        cmap="viridis",
        label="Pressure (hPa)"
    )
