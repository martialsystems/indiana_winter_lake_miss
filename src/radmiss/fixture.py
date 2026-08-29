# Copyright (c) 2026 Martial Systems LLC
"""Synthetic stations. Planted misses in the lake sector and at far range."""

from __future__ import annotations

import numpy as np

from radmiss.config import IN_LAT, IN_LON, LIVE_WINDOWS, PRODUCT
from radmiss.features import lake_sector
from radmiss.pack import RainPack
from radmiss.pair import assemble, days_in_windows
from radmiss.radar import nearest_radar_km


def _grid_stations(n_lat: int = 6, n_lon: int = 8) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    lats = np.linspace(IN_LAT[0] + 0.25, IN_LAT[1] - 0.25, n_lat)
    lons = np.linspace(IN_LON[0] + 0.25, IN_LON[1] - 0.25, n_lon)
    yy, xx = np.meshgrid(lats, lons, indexing="ij")
    lat = yy.reshape(-1)
    lon = xx.reshape(-1)
    ids = np.array([f"IN-FX-{i+1:02d}" for i in range(lat.size)], dtype=object)
    return ids, lat, lon


def build_fixture(*, seed: int = 7) -> RainPack:
    rng = np.random.default_rng(seed)
    days = days_in_windows(LIVE_WINDOWS)
    dates_u = np.array([np.datetime64(d.isoformat()) for d in days])
    ids, slat, slon = _grid_stations()
    n_st = ids.size
    n_d = dates_u.size
    lake = lake_sector(slat, slon)
    rng_km = nearest_radar_km(slat, slon)
    far = rng_km >= 80.0

    true = rng.gamma(0.4, 0.18, size=(n_d, n_st))
    bursts = rng.random((n_d, n_st)) < 0.08
    true = true + bursts * rng.gamma(1.4, 0.4, size=(n_d, n_st))
    true = np.clip(true, 0.0, None)
    gauge = np.clip(true + rng.normal(0.0, 0.03, size=true.shape), 0.0, None)
    mrms = true + rng.normal(0.0, 0.04, size=true.shape)
    # Planted amount misses in the lake sector.
    extra = rng.uniform(0.30, 0.70, size=true.shape)
    mrms[:, lake] = mrms[:, lake] + extra[:, lake]
    mrms[:, far] = mrms[:, far] + rng.uniform(0.35, 0.80, size=(n_d, int(far.sum())))
    # Planted CSI misses at far range: radar stays dry on some wet gages.
    flip = rng.random((n_d, n_st)) < 0.40
    far_wet = far[None, :] & (gauge > 0.12) & flip
    mrms = np.where(far_wet, 0.0, mrms)
    mrms = np.clip(mrms, 0.0, None)
    std = np.clip(0.02 + 0.15 * extra, 0.0, None)
    hour = np.full((n_d, n_st), 7.0)
    hour[:, lake] = 5.5
    hour[:, far] = 8.5

    dates = np.repeat(dates_u, n_st)
    pack = assemble(
        dates=dates,
        station_id=np.tile(ids, n_d),
        lat=np.tile(slat, n_d),
        lon=np.tile(slon, n_d),
        gauge_in=gauge.reshape(-1),
        mrms_in=mrms.reshape(-1),
        mrms_std_in=std.reshape(-1),
        obs_hour=hour.reshape(-1),
        source="fixture",
        extra={"planted_lake": True, "n_days": n_d, "product": PRODUCT},
    )
    pack.product = PRODUCT
    return pack
