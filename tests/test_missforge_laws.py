# Copyright (c) 2026 Martial Systems LLC

import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))

from missforge._bootstrap import ensure_paths

ensure_paths()

from graphforge.product_law import LawBlockedError

from missforge.gate import require_claims, require_fetch, require_no_p_sfha, require_split
from missforge.product_laws import laws


def test_laws() -> None:
    require_no_p_sfha(thread_id="t.p.ok")
    with pytest.raises(LawBlockedError):
        require_no_p_sfha(p_sfha_feature=True, thread_id="t.p.bad")
    require_split(thread_id="t.s.ok")
    with pytest.raises(LawBlockedError):
        require_split(random_split=True, thread_id="t.s.rand")
    with pytest.raises(LawBlockedError):
        require_split(jja_in_pack=True, thread_id="t.s.jja")
    require_fetch(cocorahs_ok=True, mrms_ok=True, product_is_radar_only=True, thread_id="t.f.ok")
    with pytest.raises(LawBlockedError):
        require_fetch(
            cocorahs_ok=True,
            mrms_ok=True,
            product_is_radar_only=True,
            product_is_gauge_corr=True,
            thread_id="t.f.gc",
        )
    require_claims(n_figures=2, thread_id="t.c.ok")
    with pytest.raises(LawBlockedError):
        require_claims(n_figures=3, thread_id="t.c.fig")
    with pytest.raises(LawBlockedError):
        require_claims(miss_as_water=True, thread_id="t.c.wet")
    with pytest.raises(LawBlockedError):
        require_claims(amount_as_product=True, thread_id="t.c.amt")
    assert {row["id"] for row in laws()} == {
        "miss.no_p_sfha",
        "miss.spatial_split",
        "miss.fetch_radar_only",
        "miss.claim_bans",
    }
