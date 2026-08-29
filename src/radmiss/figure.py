# Copyright (c) 2026 Martial Systems LLC
"""Two figures: held-out miss map, then miss rate by factor."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import numpy as np

from radmiss.claims import require_clean
from radmiss.config import (
    BIAS_MAP_PAD_DEG,
    FIXTURE_FACTORS_SUBTITLE,
    FIXTURE_MISS_SUBTITLE,
    INDIANA_RING,
    LIVE_FACTORS_SUBTITLE,
    LIVE_MISS_SUBTITLE,
    MAX_FIGURES,
    QUESTION,
)
from radmiss.errors import FigureCapError


def _cap(n: int) -> None:
    if n > MAX_FIGURES:
        raise FigureCapError(f"this tree stops at {MAX_FIGURES} figures")


def _caption(fig, subtitle: str) -> None:
    lines = [ln.strip() for ln in subtitle.split(". ") if ln.strip()]
    if len(lines) >= 2:
        fig.text(0.5, 0.055, lines[0].rstrip(".") + ".", ha="center", fontsize=8)
        fig.text(0.5, 0.022, ". ".join(lines[1:]), ha="center", fontsize=7.5)
        fig.subplots_adjust(bottom=0.12, top=0.93, left=0.12, right=0.88)
    else:
        fig.text(0.5, 0.03, subtitle, ha="center", fontsize=8)
        fig.subplots_adjust(bottom=0.10, top=0.93, left=0.12, right=0.88)


def write_miss_map(dest: Path, *, fit: dict[str, Any], title: str, subtitle: str) -> Path:
    require_clean(title, source="fig1_title")
    require_clean(subtitle, source="fig1_sub")
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    rows = fit["station_miss"]
    lon = np.array([r["lon"] for r in rows], dtype=float)
    lat = np.array([r["lat"] for r in rows], dtype=float)
    rate = np.array([r["miss_rate"] for r in rows], dtype=float)
    ring = np.asarray(INDIANA_RING, dtype=float)
    fig, ax = plt.subplots(figsize=(6.8, 7.6))
    ax.plot(ring[:, 0], ring[:, 1], color="#64748b", lw=1.1)
    sc = ax.scatter(
        lon,
        lat,
        c=rate,
        cmap="YlOrRd",
        vmin=0.0,
        vmax=max(0.25, float(np.nanpercentile(rate, 95))),
        s=28,
        edgecolors="#0f172a",
        linewidths=0.3,
        zorder=3,
    )
    pad = BIAS_MAP_PAD_DEG
    ax.set_xlim(float(ring[:, 0].min()) - pad, float(ring[:, 0].max()) + pad)
    ax.set_ylim(float(ring[:, 1].min()) - pad, float(ring[:, 1].max()) + pad)
    ax.set_aspect("equal", adjustable="box")
    cb = fig.colorbar(sc, ax=ax, fraction=0.046, pad=0.04)
    cb.set_label("miss rate", fontsize=8)
    ax.set_xlabel("lon")
    ax.set_ylabel("lat")
    ax.set_title(title, fontsize=10)
    dest.parent.mkdir(parents=True, exist_ok=True)
    _caption(fig, subtitle)
    fig.savefig(dest, dpi=130, bbox_inches="tight", pad_inches=0.18)
    plt.close(fig)
    return dest


def write_strata(dest: Path, *, fit: dict[str, Any], title: str, subtitle: str) -> Path:
    require_clean(title, source="fig2_title")
    require_clean(subtitle, source="fig2_sub")
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    order = (
        "lake_sector",
        "not_lake",
        "obs_before_7",
        "obs_7_or_later",
        "central",
        "eastern",
        "far_radar",
        "near_radar",
        "convective",
        "stratiform",
    )
    labels = {
        "obs_before_7": "hour < 7",
        "obs_7_or_later": "hour >= 7",
        "central": "Central tz",
        "eastern": "Eastern tz",
        "lake_sector": "NW lake sector",
        "not_lake": "not lake",
        "far_radar": "range >= 80 km",
        "near_radar": "range < 80 km",
        "convective": "high 3×3 std",
        "stratiform": "low 3×3 std",
    }
    st = fit["strata"]
    names = [labels[k] for k in order]
    rates = [st[k]["rate"] for k in order]
    prev = fit["prevalence"]["union"]
    fig, ax = plt.subplots(figsize=(8.2, 4.6))
    ax.barh(names[::-1], rates[::-1], color="#b45309")
    ax.axvline(prev, color="#0f172a", lw=1.2, linestyle="--")
    ax.set_xlabel("held-out miss rate among wet days")
    ax.set_title(title, fontsize=10)
    dest.parent.mkdir(parents=True, exist_ok=True)
    fig.subplots_adjust(bottom=0.22, top=0.90, left=0.28, right=0.97)
    fig.text(0.5, 0.08, subtitle.split(". ")[0].rstrip(".") + ".", ha="center", fontsize=8)
    rest = ". ".join(ln.strip() for ln in subtitle.split(". ")[1:] if ln.strip())
    if rest:
        fig.text(0.5, 0.035, rest, ha="center", fontsize=7.5)
    fig.savefig(dest, dpi=130, bbox_inches="tight", pad_inches=0.2)
    plt.close(fig)
    return dest


def write_two(log_dir: Path, *, fit: dict[str, Any], live: bool = False) -> list[Path]:
    map_sub = LIVE_MISS_SUBTITLE if live else FIXTURE_MISS_SUBTITLE
    fac_sub = LIVE_FACTORS_SUBTITLE if live else FIXTURE_FACTORS_SUBTITLE
    require_clean(QUESTION, source="question")
    paths = [
        write_miss_map(
            log_dir / "miss_map.png",
            fit=fit,
            title="Held-out station miss rate",
            subtitle=map_sub,
        ),
        write_strata(
            log_dir / "miss_factors.png",
            fit=fit,
            title="Lake vs rest (held-out winter)",
            subtitle=fac_sub,
        ),
    ]
    _cap(len(paths))
    return paths
