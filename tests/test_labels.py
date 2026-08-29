# Copyright (c) 2026 Martial Systems LLC

import numpy as np

from radmiss.features import matrix_x
from radmiss.fixture import build_fixture
from radmiss.labels import amount_miss, csi_miss, miss_union
from radmiss.models import fit_pack
from radmiss.split import row_masks


def test_fixture_recovers_planted_lake_and_range() -> None:
    pack = build_fixture()
    fit = fit_pack(pack)
    x = matrix_x(pack)
    assert "mrms_in" not in fit["feature_names"]
    assert "gauge" not in "".join(fit["feature_names"])
    assert x.shape[1] == 5
    train, hold = row_masks(pack)
    assert not set(pack.station_id[train].astype(str)) & set(pack.station_id[hold].astype(str))
    y = miss_union(pack)
    assert y[hold].mean() > 0.05
    lake = fit["strata"]["lake_sector"]["rate"]
    rest = fit["strata"]["not_lake"]["rate"]
    far = fit["strata"]["far_radar"]["rate"]
    near = fit["strata"]["near_radar"]["rate"]
    assert lake > rest
    assert far >= near * 0.9
    assert fit["prevalence"]["union"] >= fit["prevalence"]["amount"]
    assert amount_miss(pack).any()
    assert csi_miss(pack).any()
    # Classifier is diagnostic; planted signal should beat a coin-flip AUC.
    assert fit["classifier"]["hgb"]["auc"] > 0.55
    assert fit["gauge_as_feature"] is False
    assert fit["amount_as_feature"] is False
