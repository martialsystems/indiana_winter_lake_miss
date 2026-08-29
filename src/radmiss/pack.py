# Copyright (c) 2026 Martial Systems LLC
"""Paired station-day rain plus observer hour and 24H texture. Inches."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

import numpy as np

from radmiss.config import PRODUCT


@dataclass
class RainPack:
    dates: np.ndarray
    station_id: np.ndarray
    lat: np.ndarray
    lon: np.ndarray
    gauge_in: np.ndarray
    mrms_in: np.ndarray
    mrms_std_in: np.ndarray
    obs_hour: np.ndarray
    range_km: np.ndarray
    source: str = "fixture"
    product: str = PRODUCT
    extra: dict[str, Any] = field(default_factory=dict)

    @property
    def n_obs(self) -> int:
        return int(self.dates.shape[0])

    @property
    def n_stations(self) -> int:
        return int(np.unique(self.station_id).shape[0])
