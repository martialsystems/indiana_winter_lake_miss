# Copyright (c) 2026 Martial Systems LLC
"""Miss rates and a leak-free classifier vs prevalence. Not an inches model."""

from __future__ import annotations

from typing import Any

import numpy as np
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import brier_score_loss, roc_auc_score
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

from radmiss.config import FEATURE_NAMES, RANGE_FAR_KM, WET_DAY_IN
from radmiss.errors import SplitError
from radmiss.features import is_central, lake_sector, matrix_x
from radmiss.labels import amount_miss, csi_miss, miss_union
from radmiss.pack import RainPack
from radmiss.split import assert_split, jja_mask, row_masks


def _rate(y: np.ndarray) -> float:
    y = np.asarray(y, dtype=bool)
    if y.size == 0:
        return float("nan")
    return float(y.mean())


def _group_rate(y: np.ndarray, mask: np.ndarray) -> dict[str, float]:
    m = np.asarray(mask, dtype=bool)
    return {"n": int(m.sum()), "rate": _rate(y[m])}


def fit_pack(pack: RainPack) -> dict[str, Any]:
    train, hold = row_masks(pack)
    assert_split(pack, train, hold)
    x = matrix_x(pack)
    y = miss_union(pack)
    y_amt = amount_miss(pack)
    y_csi = csi_miss(pack)
    wet = (np.asarray(pack.gauge_in, dtype=float) >= WET_DAY_IN) | (
        np.asarray(pack.mrms_in, dtype=float) >= WET_DAY_IN
    )
    ok = np.isfinite(x).all(axis=1)
    train = train & ok
    hold = hold & ok
    hold_wet = hold & wet
    train_wet = train & wet
    if not train.any() or not hold.any():
        raise SplitError("no valid rows in train or holdout")

    x_tr, x_ho = x[train_wet], x[hold_wet]
    y_tr, y_ho = y[train_wet], y[hold_wet]
    y_amt_ho, y_csi_ho = y_amt[hold_wet], y_csi[hold_wet]
    if not train_wet.any() or not hold_wet.any():
        raise SplitError("no wet rows in train or holdout")

    prev = float(y_tr.mean())
    yhat_prev = np.full(y_ho.shape, prev, dtype=float)

    logit = Pipeline(
        [("scale", StandardScaler()), ("clf", LogisticRegression(max_iter=400, random_state=0))]
    )
    logit.fit(x_tr, y_tr.astype(int))
    p_logit = logit.predict_proba(x_ho)[:, 1]

    hgb = HistGradientBoostingClassifier(
        max_depth=3,
        max_iter=80,
        learning_rate=0.08,
        min_samples_leaf=30,
        random_state=0,
    )
    hgb.fit(x_tr, y_tr.astype(int))
    p_hgb = hgb.predict_proba(x_ho)[:, 1]

    def _cls(y_true: np.ndarray, p: np.ndarray) -> dict[str, float]:
        out = {"brier": float(brier_score_loss(y_true, p)), "n": int(y_true.size)}
        if y_true.min() != y_true.max():
            out["auc"] = float(roc_auc_score(y_true, p))
        else:
            out["auc"] = float("nan")
        return out

    lat_ho = np.asarray(pack.lat, dtype=float)[hold_wet]
    lon_ho = np.asarray(pack.lon, dtype=float)[hold_wet]
    hour_ho = np.asarray(pack.obs_hour, dtype=float)[hold_wet]
    range_ho = np.asarray(pack.range_km, dtype=float)[hold_wet]
    conv_ho = np.asarray(pack.mrms_std_in, dtype=float)[hold_wet]
    conv_tr = np.asarray(pack.mrms_std_in, dtype=float)[train_wet]
    conv_tr = conv_tr[np.isfinite(conv_tr)]
    conv_cut = float(np.nanmedian(conv_tr)) if conv_tr.size else 0.0

    strata = {
        "obs_before_7": _group_rate(y_ho, hour_ho < 7.0),
        "obs_7_or_later": _group_rate(y_ho, hour_ho >= 7.0),
        "central": _group_rate(y_ho, is_central(lat_ho, lon_ho)),
        "eastern": _group_rate(y_ho, ~is_central(lat_ho, lon_ho)),
        "lake_sector": _group_rate(y_ho, lake_sector(lat_ho, lon_ho)),
        "not_lake": _group_rate(y_ho, ~lake_sector(lat_ho, lon_ho)),
        "far_radar": _group_rate(y_ho, range_ho >= RANGE_FAR_KM),
        "near_radar": _group_rate(y_ho, range_ho < RANGE_FAR_KM),
        "convective": _group_rate(y_ho, conv_ho >= conv_cut),
        "stratiform": _group_rate(y_ho, conv_ho < conv_cut),
    }

    st = np.asarray(pack.station_id, dtype=str)[hold_wet]
    station_miss = []
    for sid in np.unique(st):
        m = st == sid
        station_miss.append(
            {
                "station_id": str(sid),
                "lat": float(lat_ho[m][0]),
                "lon": float(lon_ho[m][0]),
                "n": int(m.sum()),
                "miss_rate": _rate(y_ho[m]),
                "amount_rate": _rate(y_amt_ho[m]),
                "csi_rate": _rate(y_csi_ho[m]),
            }
        )

    return {
        "n_train": int(train.sum()),
        "n_holdout": int(hold.sum()),
        "n_holdout_wet": int(hold_wet.sum()),
        "n_train_stations": int(np.unique(pack.station_id[train]).shape[0]),
        "n_holdout_stations": int(np.unique(st).shape[0]),
        "feature_names": list(FEATURE_NAMES),
        "prevalence": {
            "union": _rate(y_ho),
            "amount": _rate(y_amt_ho),
            "csi": _rate(y_csi_ho),
        },
        "classifier": {
            "prevalence": {**_cls(y_ho, yhat_prev), "name": "prevalence"},
            "logit": {**_cls(y_ho, p_logit), "name": "Logit"},
            "hgb": {**_cls(y_ho, p_hgb), "name": "HGB"},
        },
        "strata": strata,
        "conv_cut": conv_cut,
        "station_miss": station_miss,
        "august_2026_in_train": False,
        "jja_in_pack": bool(np.any(jja_mask(pack.dates))),
        "random_split": False,
        "station_leak": False,
        "gauge_as_feature": False,
        "amount_as_feature": False,
    }
