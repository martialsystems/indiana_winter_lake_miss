# Copyright (c) 2026 Martial Systems LLC
"""Miss labels. Amount 0.25 in or CSI disagreement at 0.10 in."""

from __future__ import annotations

import numpy as np

from radmiss.config import AMOUNT_MISS_IN, WET_DAY_IN
from radmiss.pack import RainPack


def amount_miss(pack: RainPack) -> np.ndarray:
    err = np.abs(np.asarray(pack.mrms_in, dtype=float) - np.asarray(pack.gauge_in, dtype=float))
    return err > AMOUNT_MISS_IN


def csi_miss(pack: RainPack) -> np.ndarray:
    g = np.asarray(pack.gauge_in, dtype=float) >= WET_DAY_IN
    r = np.asarray(pack.mrms_in, dtype=float) >= WET_DAY_IN
    return g != r


def miss_union(pack: RainPack) -> np.ndarray:
    return amount_miss(pack) | csi_miss(pack)
