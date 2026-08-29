#!/usr/bin/env python3
# Copyright (c) 2026 Martial Systems LLC
"""Rebuild live figures from locked JSON. Does not re-fit."""

from __future__ import annotations

import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(REPO), str(REPO / "src")]

from radmiss.config import LIVE_FACTORS_SUBTITLE, LIVE_MISS_SUBTITLE  # noqa: E402
from radmiss.figure import write_miss_map, write_strata  # noqa: E402


def main() -> int:
    log_dir = Path(sys.argv[1]) if len(sys.argv) > 1 else REPO / "logs" / "in_live"
    report = json.loads((log_dir / "stage_c_report.json").read_text(encoding="utf-8"))
    write_miss_map(
        log_dir / "miss_map.png",
        fit={"station_miss": report["station_miss"]},
        title="Held-out station miss rate",
        subtitle=LIVE_MISS_SUBTITLE,
    )
    write_strata(
        log_dir / "miss_factors.png",
        fit={"strata": report["strata"], "prevalence": report["prevalence"]},
        title="Lake vs rest (held-out winter)",
        subtitle=LIVE_FACTORS_SUBTITLE,
    )
    print(LIVE_MISS_SUBTITLE)
    print(LIVE_FACTORS_SUBTITLE)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
