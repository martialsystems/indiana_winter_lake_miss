# Copyright (c) 2026 Martial Systems LLC
"""Leak-free miss features. Gage and 24H amount are the label, never columns."""

from __future__ import annotations

import numpy as np

from radmiss.config import (
    CENTRAL_NW,
    CENTRAL_SW,
    FEATURE_NAMES,
    LAKE_LAT_MIN,
    LAKE_LON_MAX,
)
from radmiss.pack import RainPack


def is_central(lat: np.ndarray, lon: np.ndarray) -> np.ndarray:
    lat = np.asarray(lat, dtype=float)
    lon = np.asarray(lon, dtype=float)
    nw = (lat >= CENTRAL_NW[0]) & (lon <= CENTRAL_NW[1])
    sw = (lat <= CENTRAL_SW[0]) & (lon <= CENTRAL_SW[1])
    return nw | sw


def lake_sector(lat: np.ndarray, lon: np.ndarray) -> np.ndarray:
    return (np.asarray(lat, dtype=float) >= LAKE_LAT_MIN) & (np.asarray(lon, dtype=float) <= LAKE_LON_MAX)


def matrix_x(pack: RainPack) -> np.ndarray:
    lat = np.asarray(pack.lat, dtype=float)
    lon = np.asarray(pack.lon, dtype=float)
    x = np.column_stack(
        [
            np.asarray(pack.obs_hour, dtype=float),
            is_central(lat, lon).astype(float),
            np.asarray(pack.range_km, dtype=float),
            lake_sector(lat, lon).astype(float),
            np.asarray(pack.mrms_std_in, dtype=float),
        ]
    )
    if x.shape[1] != len(FEATURE_NAMES):
        raise RuntimeError("feature width drifted")
    return x
