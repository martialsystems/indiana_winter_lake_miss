# Agent notes: indiana_winter_lake_miss

Public GitHub. MIT. Question: Does the RadarOnly miss rate jump in the northwest lake sector in winter?

Live: winter lake 0.391 vs 0.375. JJA was 0.375 vs 0.379. Union 0.377. Still a small bump, not a jump. Do not chase 0.016. NDJFM only. Holdout blocks frozen from `ac36f0f`. JJA miss `1416da1` stays frozen.

Do not re-fit inches. Do not restamp JJA miss figures. Do not chase a 0.03. GaugeCorr stays out. Do not restamp rain-stage. Do not add a Maps tree until STN has 2026 HWMs. Do not add White Lick or an Eagle Creek cousin.

Lake sector: lat >= 41.3 and lon <= -86.8. Features exclude gage and 24H amount.

`missforge/` is the GraphForge pin. JJA dates refuse.

Research index: https://gist.github.com/martialsystems/66b896b0a4a0b8cba2b478aef64312f3

## Verify

`python3 ~/agent_laws_verify_before_done/vbd_gate.py check --app-root . --claim-done`

`vbd.runtime.json` runs pytest, `scripts/run_fixture.py`, and `missforge/scripts/sanity_missforge.py`.
