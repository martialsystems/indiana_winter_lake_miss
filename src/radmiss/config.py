# Copyright (c) 2026 Martial Systems LLC
"""Locked winter miss-map contract. Same stations as indiana_cocorahs_mrms ac36f0f; NDJFM only."""

from __future__ import annotations

from datetime import date
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
PARENT_HOLDOUT_PATH = REPO_ROOT / "data" / "parent_holdout.json"

QUESTION = "Does the RadarOnly miss rate jump in the northwest lake sector in winter?"
USER_AGENT = "MartialSystemsResearch/indiana_winter_lake_miss"
MAX_FIGURES = 2
WY2024_END = date(2024, 9, 30)
HOLDOUT_START = date(2024, 10, 1)
IN_LAT = (37.77, 41.76)
IN_LON = (-88.10, -84.78)
BLOCK_DEG = 0.5
HOLDOUT_BLOCK_STRIDE = 4
HOLDOUT_BLOCK_OFFSET = 0
# Parent amount used 30 days for inch RMSE. Winter observers are sparse;
# requiring 30 NDJFM days drops the lake-sector holdout to empty.
MIN_STATION_DAYS = 5
MIN_LIVE_DAYS = 30
OBS_HOUR_MIN = 5.0
OBS_HOUR_MAX = 9.0
WET_DAY_IN = 0.10
AMOUNT_MISS_IN = 0.25
MM_PER_INCH = 25.4
MRMS_ZERO_MM = 0.01
PRODUCT = "RadarOnly_QPE_24H"
REFUSED_PRODUCTS = ("GaugeCorr", "MultiSensor")
PARENT_SCIENCE = "ac36f0f"
JJA_MISS_CAPTION = "1416da1"
NDJFM_MONTHS = (11, 12, 1, 2, 3)
LIVE_WINDOWS = (
    (date(2022, 11, 1), date(2023, 3, 31)),
    (date(2023, 11, 1), date(2024, 3, 31)),
    (date(2024, 11, 1), date(2025, 3, 31)),
    (date(2025, 11, 1), date(2026, 3, 31)),
)
COCORAHS_EXPORT_URL = (
    "https://data.cocorahs.org/export/exportreports.aspx"
    "?ReportType=Daily&Format=CSV&State=IN"
    "&StartDate={start}&EndDate={end}&ReportDateType=reportdate"
)
MRMS_URL = (
    "https://noaa-mrms-pds.s3.amazonaws.com/CONUS/RadarOnly_QPE_24H_00.00/"
    "{stamp}/MRMS_RadarOnly_QPE_24H_00.00_{stamp}-120000.grib2.gz"
)
RADARS = (
    ("KIND", 39.7075, -86.2803),
    ("KIWX", 41.3586, -85.7000),
    ("KVWX", 38.2603, -87.7247),
    ("KILN", 39.4203, -83.8217),
    ("KLOT", 41.6044, -88.0847),
    ("KLVX", 37.9753, -85.9439),
)
PARENT_MRMS_CACHE = Path.home() / "indiana_cocorahs_mrms" / "data" / "raw" / "mrms"
LAKE_LAT_MIN = 41.3
LAKE_LON_MAX = -86.8
# Central-time boxes: NW (Lake/Porter/LaPorte/Newton/Jasper) and SW (Evansville group).
CENTRAL_NW = (40.95, -87.02)
CENTRAL_SW = (38.45, -86.75)
FEATURE_NAMES = ("obs_hour", "is_central", "range_km", "lake_sector", "convective")
CONV_P75_NAME = "convective"
RANGE_FAR_KM = 80.0
INDIANA_RING = (
    (-85.9901, 41.7597),
    (-84.8070, 41.7597),
    (-84.8070, 41.6940),
    (-84.8016, 40.5000),
    (-84.8180, 39.1034),
    (-84.8947, 39.0596),
    (-84.8125, 38.7857),
    (-84.9878, 38.7803),
    (-85.1740, 38.6872),
    (-85.4314, 38.7310),
    (-85.4205, 38.5338),
    (-85.5902, 38.4517),
    (-85.6560, 38.3257),
    (-85.8312, 38.2764),
    (-85.9243, 38.0245),
    (-86.0394, 37.9587),
    (-86.2639, 38.0518),
    (-86.3022, 38.1669),
    (-86.5213, 38.0409),
    (-86.5049, 37.9313),
    (-86.7294, 37.8930),
    (-86.7952, 37.9916),
    (-87.0471, 37.8930),
    (-87.1293, 37.7889),
    (-87.3812, 37.9368),
    (-87.5127, 37.9040),
    (-87.6003, 37.9752),
    (-87.6824, 37.9040),
    (-87.9344, 37.8930),
    (-88.0275, 37.7999),
    (-88.0603, 37.8656),
    (-88.0001, 38.1011),
    (-87.9234, 38.1504),
    (-87.9508, 38.2764),
    (-87.8358, 38.2928),
    (-87.6551, 38.5064),
    (-87.6222, 38.6379),
    (-87.4962, 38.7803),
    (-87.5127, 38.9555),
    (-87.6386, 39.1691),
    (-87.5400, 39.3499),
    (-87.5400, 41.7104),
    (-87.4250, 41.6447),
    (-87.1183, 41.6447),
    (-86.8226, 41.7597),
    (-85.9901, 41.7597),
)
BIAS_MAP_PAD_DEG = 0.18
LIVE_MISS_SUBTITLE = (
    "Held-out wet-day miss rate, not water. NDJFM. 12Z 24h vs 7am local; volunteer QC."
)
JJA_PARENT_LAKE_RATE = 0.375
JJA_PARENT_NOT_LAKE_RATE = 0.379
LIVE_FACTORS_SUBTITLE = (
    "Winter lake 0.391 vs 0.375. JJA parent lock 0.375 vs 0.379. "
    "Still a small bump, not a jump. Not a new QPE."
)
FIXTURE_MISS_SUBTITLE = (
    "Fixture planted lake misses in NDJFM. Does not rescue live skill."
)
FIXTURE_FACTORS_SUBTITLE = (
    "Fixture: dashed line is planted miss rate. Does not rescue live skill."
)
HUC8_REFUSED = "05120201"
