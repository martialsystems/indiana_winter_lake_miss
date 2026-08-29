# Copyright (c) 2026 Martial Systems LLC
"""RadarOnly 24H at 12Z. Returns cell inches and 3x3 std (texture)."""

from __future__ import annotations

from datetime import date
from pathlib import Path

import numpy as np
import rasterio
from rasterio.windows import from_bounds

from radmiss.config import (
    IN_LAT,
    IN_LON,
    MM_PER_INCH,
    MRMS_URL,
    MRMS_ZERO_MM,
    PARENT_MRMS_CACHE,
    PRODUCT,
    REFUSED_PRODUCTS,
)
from radmiss.errors import FetchError
from radmiss.http import get_bytes

_PAD_DEG = 0.03


def mrms_url(day: date) -> str:
    stamp = day.strftime("%Y%m%d")
    return MRMS_URL.format(stamp=stamp)


def assert_radar_only_url(url: str) -> None:
    if "GaugeCorr" in url or "MultiSensor" in url:
        raise FetchError("URL is not RadarOnly")
    if PRODUCT not in url:
        raise FetchError("URL is not RadarOnly_QPE_24H")


def _element_ok(tags: dict[str, str]) -> None:
    elem = str(tags.get("GRIB_ELEMENT") or "")
    for token in REFUSED_PRODUCTS:
        if token in elem:
            raise FetchError(f"GRIB is {elem}, not {PRODUCT}")
    if "RadarOnly" not in elem:
        raise FetchError(f"GRIB is {elem or 'unknown'}, not {PRODUCT}")


def cache_day(day: date, dest_dir: Path, *, getter=get_bytes) -> Path:
    assert_radar_only_url(mrms_url(day))
    stamp = day.strftime("%Y%m%d")
    dest_dir.mkdir(parents=True, exist_ok=True)
    path = dest_dir / f"{stamp}.grib2.gz"
    if path.is_file() and path.stat().st_size > 0:
        return path
    parent = PARENT_MRMS_CACHE / f"{stamp}.grib2.gz"
    if parent.is_file() and parent.stat().st_size > 0:
        path.write_bytes(parent.read_bytes())
        return path
    body = getter(mrms_url(day))
    if not body:
        raise FetchError(f"empty MRMS {day.isoformat()}")
    path.write_bytes(body)
    return path


def sample_stations(
    path: Path,
    lat: np.ndarray,
    lon: np.ndarray,
) -> tuple[np.ndarray, np.ndarray]:
    """Cell inches and 3x3 std inches. Texture, not the 24H amount as a feature."""
    lat = np.asarray(lat, dtype=float)
    lon = np.asarray(lon, dtype=float)
    src = str(path)
    if src.endswith(".gz"):
        src = f"/vsigzip/{path.resolve()}"
    with rasterio.open(src) as ds:
        _element_ok(ds.tags(1) if ds.count else {})
        west, south, east, north = (
            IN_LON[0] - _PAD_DEG,
            IN_LAT[0] - _PAD_DEG,
            IN_LON[1] + _PAD_DEG,
            IN_LAT[1] + _PAD_DEG,
        )
        win = from_bounds(west, south, east, north, ds.transform)
        grid = ds.read(1, window=win)
        transform = ds.window_transform(win)
    grid = np.asarray(grid, dtype=float)
    grid = np.where(grid < MRMS_ZERO_MM, 0.0, grid)
    inv = ~transform
    h, w = grid.shape
    cell = np.full(lat.shape, np.nan, dtype=float)
    std = np.full(lat.shape, np.nan, dtype=float)
    for i in range(lat.size):
        c, r = inv * (float(lon[i]), float(lat[i]))
        rr, cc = int(np.floor(r)), int(np.floor(c))
        if rr < 0 or cc < 0 or rr >= h or cc >= w:
            continue
        cell[i] = grid[rr, cc]
        r0, r1 = max(0, rr - 1), min(h, rr + 2)
        c0, c1 = max(0, cc - 1), min(w, cc + 2)
        patch = grid[r0:r1, c0:c1]
        std[i] = float(np.nanstd(patch))
    return cell / MM_PER_INCH, std / MM_PER_INCH
