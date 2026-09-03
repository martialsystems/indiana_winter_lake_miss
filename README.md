# Indiana winter lake-sector RadarOnly miss

Does the RadarOnly miss rate jump in the northwest lake sector in winter?

No. Wet-day union miss is 0.377, the same neighborhood as JJA 0.378. Lake 0.391 vs 0.375. JJA was 0.375 vs 0.379. That is a 0.016 bump, not a jump. Central vs Eastern 0.406 vs 0.369 is larger and still small. HGB Brier 0.221 vs 0.235, AUC 0.63: you cannot really predict the miss.

Same CoCoRaHS stations and spatial blocks as amount science `ac36f0f`. NDJFM only. Summer already said no. Winter is the test of that sentence, and it stays a small bump. Miss map, not a new QPE. Do not chase 0.016.

GaugeCorr stays out. Amount table `ac36f0f` and JJA miss `1416da1` stay frozen. Rain-stage stays frozen. Maps wait on STN 2026 HWMs. White Lick waits.

Parent amount: [![indiana_cocorahs_mrms](https://img.shields.io/badge/indiana__cocorahs__mrms-2e7d32?style=for-the-badge)](https://github.com/martialsystems/indiana_cocorahs_mrms)
JJA miss: [![indiana_radar_miss](https://img.shields.io/badge/indiana__radar__miss-2e7d32?style=for-the-badge)](https://github.com/martialsystems/indiana_radar_miss)
[![Precip writeup](https://img.shields.io/badge/Precip_writeup-2e7d32?style=for-the-badge)](https://gist.github.com/martialsystems/b5f900aad37487bb8c0206a321c1ed5c)
[![Open the research console](https://img.shields.io/badge/Open_the_research_console-2e7d32?style=for-the-badge)](https://martialsystems.github.io/indiana_wx_pages/)

Holdout wet n=8291 (189 stations). 12Z 24h vs 7am local; volunteer QC.

Residual: CoCoRaHS winter dailies are observer liquid equivalent.

![Figure 1. Miss map](logs/in_live/miss_map.png)

Figure 1. Held-out wet-day miss rate, not water. NDJFM. 12Z 24h vs 7am local; volunteer QC.

![Figure 2. Lake vs rest](logs/in_live/miss_factors.png)

Figure 2. Winter lake 0.391 vs 0.375. JJA was 0.375 vs 0.379. Still a small bump, not a jump. Not a new QPE.

## Live rates (held-out wet days)

Locked from `logs/in_live/stage_c_report.json`.

| Slice | n | Miss rate |
|-------|--:|----------:|
| Union | 8291 | 0.377 |
| Amount > 0.25 in | 8291 | 0.168 |
| CSI at 0.10 in | 8291 | 0.233 |
| NW lake sector | 1230 | 0.391 |
| not lake | 7061 | 0.375 |
| hour < 7 | 907 | 0.404 |
| hour >= 7 | 7384 | 0.374 |
| Central tz | 1977 | 0.406 |
| Eastern tz | 6314 | 0.369 |
| range >= 80 km | 1911 | 0.329 |
| range < 80 km | 6380 | 0.392 |
| high 3x3 std | 4599 | 0.328 |
| low 3x3 std | 3692 | 0.439 |

Train NDJFM: 2022-11-01 to 2023-03-31 and 2023-11-01 to 2024-03-31. Holdout NDJFM: 2024-11-01 to 2025-03-31 and 2025-11-01 to 2026-03-31. Holdout blocks frozen from `ac36f0f` (177 parent stations, 34 lake). Winter occupancy does not reshuffle the cut. Eligible floor is 5 paired winter days.

## Stage 0

Synthetic stations with planted NDJFM lake-sector misses. CI oracle. Does not rescue live skill.

```bash
python3.12 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
PYTHONPATH=src:. python3 scripts/run_fixture.py logs/stage0_fixture
.venv/bin/python -m pytest tests -q
PYTHONPATH=src:. python3 scripts/run_live.py logs/in_live data/raw/mrms
```

Do not use stock `/usr/bin/python3 -m pytest`. HTTP 404 or empty CoCoRaHS stops (`run_live.py` exit 2). Two figures max. JJA dates are refused.

| File | Role |
|------|------|
| [METHODOLOGY.md](METHODOLOGY.md) | Locked contract |
| [AGENTS.md](AGENTS.md) | Agent rules |
| [CHECKLIST.md](CHECKLIST.md) | Operator list |
| `src/radmiss/` | Pair, labels, spatial split, rates, miss map |
| `missforge/` | GraphForge pin: NDJFM only |
