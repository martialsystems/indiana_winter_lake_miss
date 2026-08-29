# Copyright (c) 2026 Martial Systems LLC

import numpy as np
import pytest

from radmiss.errors import SplitError
from radmiss.fixture import build_fixture
from radmiss.split import assert_split, row_masks


def test_parent_holdout_lock_has_lake_blocks() -> None:
    from radmiss.split import parent_holdout_blocks

    blocks = parent_holdout_blocks()
    assert len(blocks) >= 8
    import json
    from radmiss.config import PARENT_HOLDOUT_PATH

    payload = json.loads(PARENT_HOLDOUT_PATH.read_text(encoding="utf-8"))
    assert payload["parent_science"] == "ac36f0f"
    assert payload["n_lake_holdout_parent"] >= 20
    assert payload["n_holdout_stations"] == 177


def test_no_station_leak() -> None:
    pack = build_fixture()
    train, hold = row_masks(pack)
    assert_split(pack, train, hold)
    assert set(pack.station_id[train].astype(str)).isdisjoint(set(pack.station_id[hold].astype(str)))


def test_jja_dates_refused() -> None:
    pack = build_fixture()
    pack.dates = pack.dates.copy()
    pack.dates[0] = np.datetime64("2024-07-15")
    train, hold = row_masks(pack)
    with pytest.raises(SplitError, match="NDJFM"):
        assert_split(pack, train, hold)


def test_fixture_is_ndjfm() -> None:
    pack = build_fixture()
    months = (pack.dates.astype("datetime64[M]").astype(int) % 12) + 1
    assert set(months.tolist()).issubset({11, 12, 1, 2, 3})


def test_overlap_refused() -> None:
    pack = build_fixture()
    train, hold = row_masks(pack)
    hold[np.where(train)[0][0]] = True
    with pytest.raises(SplitError, match="overlap"):
        assert_split(pack, train, hold)
