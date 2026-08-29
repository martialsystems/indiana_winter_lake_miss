# Methodology: winter lake-sector RadarOnly miss

Question: Does the RadarOnly miss rate jump in the northwest lake sector in winter?

Parent amount science `ac36f0f` is frozen. JJA miss caption `1416da1` is frozen. This tree does not re-fit inches.

## Label

Amount miss: `|RadarOnly − CoCoRaHS| > 0.25 in`. CSI miss: wet/dry disagreement at 0.10 in. Union is the headline miss among wet days.

Gage and the 24H cell amount are the label. They are not features.

## Sample

NDJFM only. Train: 2022-11-01 to 2023-03-31 and 2023-11-01 to 2024-03-31. Holdout: 2024-11-01 to 2025-03-31 and 2025-11-01 to 2026-03-31. Same 0.5° / stride 4 / offset 0 blocks as the parent. Train through 2024-09-30. Holdout stations from 2024-10-01. RadarOnly 24H at 12Z. Observation hour kept (5:00 to 9:00). JJA rows are refused. Eligible floor is 5 paired winter days, not the parent's 30: a 30-day winter cut empties the lake-sector holdout.

Lake sector: lat >= 41.3 and lon <= -86.8. Unchanged from the JJA miss tree.

Live holdout: lake 0.391 vs 0.375 (n=1230 vs 7061). JJA was 0.375 vs 0.379. Union 0.377. Still a small bump, not a jump. Do not chase 0.016. HGB does not beat prevalence enough to call a predictor.

CoCoRaHS daily is the label, including melted snow when observers report it.

## Features

obs_hour; is_central (7am vs 12Z); range_km; lake_sector; convective texture (3x3 std of 24H).

## Figures

1. Held-out station miss rate. Residual miss, not water. NDJFM.
2. Lake vs not-lake first. Winter test of the JJA lake null. Not a new QPE.

## Claims

Allowed: winter miss rates; lake vs rest; 7am split, range, texture as slices.

Banned: inches RMSE as the product; GaugeCorr is independent; miss map is water; flood warning; fixture skill rescues live; a third figure; JJA dates in the pack.
