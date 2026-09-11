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
    JJA_PARENT_LAKE_RATE,
    JJA_PARENT_NOT_LAKE_RATE,
    LAKE_LAT_MIN,
    LAKE_LON_MAX,
    LIVE_MISS_SUBTITLE,
    MAX_FIGURES,
    QUESTION,
)
from radmiss.errors import FigureCapError

_PAIRS = (
    ("lake_sector", "not_lake", "lake", "not lake"),
    ("central", "eastern", "Central", "Eastern"),
    ("far_radar", "near_radar", "far", "near"),
    ("obs_before_7", "obs_7_or_later", "hour < 7", "hour >= 7"),
    ("convective", "stratiform", "high 3x3", "low 3x3"),
)


def _cap(n: int) -> None:
    if n > MAX_FIGURES:
        raise FigureCapError(f"this tree stops at {MAX_FIGURES} figures")


def _union_rate(fit: dict[str, Any], rates: np.ndarray) -> float:
    prev = fit.get("prevalence") or {}
    if "union" in prev:
        return float(prev["union"])
    return float(np.nanmean(rates))


def live_factors_subtitle(fit: dict[str, Any]) -> str:
    st = fit["strata"]
    lake = float(st["lake_sector"]["rate"])
    rest = float(st["not_lake"]["rate"])
    return (
        f"Winter lake {lake:.3f} vs {rest:.3f}. "
        f"JJA parent lock {JJA_PARENT_LAKE_RATE:.3f} vs {JJA_PARENT_NOT_LAKE_RATE:.3f}. "
        "Still a small bump, not a jump. Not a new QPE."
    )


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
    from matplotlib.colors import TwoSlopeNorm
    from matplotlib.patches import Rectangle

    rows = fit["station_miss"]
    lon = np.array([r["lon"] for r in rows], dtype=float)
    lat = np.array([r["lat"] for r in rows], dtype=float)
    rate = np.array([r["miss_rate"] for r in rows], dtype=float)
    n_wet = np.array([float(r.get("n") or 12) for r in rows], dtype=float)
    union = _union_rate(fit, rate)
    ring = np.asarray(INDIANA_RING, dtype=float)
    fig, ax = plt.subplots(figsize=(6.8, 7.6))
    ax.plot(ring[:, 0], ring[:, 1], color="#64748b", lw=1.1)
    span = max(float(np.nanmax(np.abs(rate - union))), 0.05)
    vmin = max(0.0, union - span)
    vmax = min(1.0, union + span)
    if vmin >= union:
        vmin = max(0.0, union - 0.05)
    if vmax <= union:
        vmax = min(1.0, union + 0.05)
    norm = TwoSlopeNorm(vmin=vmin, vcenter=union, vmax=vmax)
    sizes = 16.0 + 3.4 * np.sqrt(np.clip(n_wet, 1.0, None))
    lake = (lat >= LAKE_LAT_MIN) & (lon <= LAKE_LON_MAX)
    sc = ax.scatter(
        lon,
        lat,
        c=rate,
        cmap="RdBu_r",
        norm=norm,
        s=sizes,
        edgecolors="#0f172a",
        linewidths=0.3,
        zorder=3,
    )
    if lake.any():
        ax.scatter(
            lon[lake],
            lat[lake],
            s=sizes[lake] * 1.05,
            facecolors="none",
            edgecolors="#1d4ed8",
            linewidths=1.1,
            zorder=4,
        )
    pad = BIAS_MAP_PAD_DEG
    x0 = float(ring[:, 0].min()) - pad
    x1 = float(ring[:, 0].max()) + pad
    y0 = float(ring[:, 1].min()) - pad
    y1 = float(ring[:, 1].max()) + pad
    ax.set_xlim(x0, x1)
    ax.set_ylim(y0, y1)
    ax.set_aspect("equal", adjustable="box")
    if lake.any():
        box_x = float(np.min(lon[lake])) - 0.12
        box_w = (LAKE_LON_MAX - box_x) if LAKE_LON_MAX > box_x else (float(np.max(lon[lake])) + 0.12 - box_x)
        box_y = min(LAKE_LAT_MIN, float(np.min(lat[lake])) - 0.06)
        box_h = float(np.max(lat[lake])) + 0.10 - box_y
        ax.add_patch(
            Rectangle(
                (box_x, box_y),
                box_w,
                box_h,
                fill=False,
                linestyle="--",
                edgecolor="#1d4ed8",
                linewidth=1.1,
                zorder=2,
            )
        )
        ax.text(
            box_x + 0.5 * box_w,
            box_y + box_h + 0.02,
            "NW lake sector",
            ha="center",
            va="bottom",
            fontsize=8,
            color="#1d4ed8",
        )
    cb = fig.colorbar(sc, ax=ax, fraction=0.046, pad=0.04)
    cb.set_label("miss rate (center = union)", fontsize=8)
    ax.set_xlabel("lon")
    ax.set_ylabel("lat")
    ax.set_title(f"{title} (union {union:.3f})", fontsize=10)
    dest.parent.mkdir(parents=True, exist_ok=True)
    map_sub = subtitle.rstrip(".") + ". Point size is wet-day n."
    require_clean(map_sub, source="fig1_sub")
    _caption(fig, map_sub)
    fig.savefig(dest, dpi=130, bbox_inches="tight", pad_inches=0.18)
    plt.close(fig)
    return dest


def write_strata(dest: Path, *, fit: dict[str, Any], title: str, subtitle: str) -> Path:
    require_clean(title, source="fig2_title")
    require_clean(subtitle, source="fig2_sub")
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    st = fit["strata"]
    prev = float(fit["prevalence"]["union"])
    left = np.array([st[a]["rate"] for a, _b, _la, _lb in _PAIRS], dtype=float)
    right = np.array([st[b]["rate"] for _a, b, _la, _lb in _PAIRS], dtype=float)
    left_names = [la for _a, _b, la, _lb in _PAIRS]
    right_names = [lb for _a, _b, _la, lb in _PAIRS]
    x = np.arange(len(_PAIRS), dtype=float)
    width = 0.36
    fig, ax = plt.subplots(figsize=(8.6, 5.0))
    ax.axvspan(-0.55, 0.55, color="#dbeafe", zorder=0)
    left_color = ["#1d4ed8"] * 4 + ["#94a3b8"]
    right_color = ["#b45309"] * 4 + ["#cbd5e1"]
    b1 = ax.bar(x - width / 2, left, width, color=left_color, edgecolor="#0f172a", linewidth=0.4, zorder=2)
    b2 = ax.bar(x + width / 2, right, width, color=right_color, edgecolor="#0f172a", linewidth=0.4, zorder=2)
    b1[0].set_linewidth(1.4)
    b2[0].set_linewidth(1.4)
    ax.axhline(prev, color="#0f172a", lw=1.2, linestyle="--", zorder=4)
    ax.text(
        0.02,
        0.97,
        f"union {prev:.3f} (dashed)",
        transform=ax.transAxes,
        ha="left",
        va="top",
        fontsize=8,
        color="#0f172a",
    )
    for i, (rect, val) in enumerate(list(zip(b1, left)) + list(zip(b2, right))):
        weight = "bold" if i in (0, 5) else "normal"
        ax.text(
            rect.get_x() + rect.get_width() / 2,
            rect.get_height() + 0.006,
            f"{val:.3f}",
            ha="center",
            va="bottom",
            fontsize=8 if weight == "bold" else 7,
            fontweight=weight,
        )
    ax.set_xticks(x)
    xtick = [f"{a}\n{b}" for a, b in zip(left_names, right_names)]
    ax.set_xticklabels(xtick, fontsize=8)
    ax.set_ylabel("held-out miss rate among wet days")
    ax.set_ylim(0.0, max(0.50, float(np.nanmax(np.concatenate([left, right]))) + 0.06))
    ax.set_title(title, fontsize=10)
    dest.parent.mkdir(parents=True, exist_ok=True)
    fig.subplots_adjust(bottom=0.24, top=0.90, left=0.10, right=0.97)
    fig.text(0.5, 0.08, subtitle.split(". ")[0].rstrip(".") + ".", ha="center", fontsize=8)
    rest = ". ".join(ln.strip() for ln in subtitle.split(". ")[1:] if ln.strip())
    if rest:
        fig.text(0.5, 0.035, rest, ha="center", fontsize=7.5)
    fig.savefig(dest, dpi=130, bbox_inches="tight", pad_inches=0.2)
    plt.close(fig)
    return dest


def write_two(log_dir: Path, *, fit: dict[str, Any], live: bool = False) -> list[Path]:
    map_sub = LIVE_MISS_SUBTITLE if live else FIXTURE_MISS_SUBTITLE
    fac_sub = live_factors_subtitle(fit) if live else FIXTURE_FACTORS_SUBTITLE
    require_clean(QUESTION, source="question")
    paths = [
        write_miss_map(
            log_dir / "miss_map.png",
            fit=fit,
            title="Held-out miss rate, lake vs rest",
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
