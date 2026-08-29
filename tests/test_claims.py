# Copyright (c) 2026 Martial Systems LLC

from radmiss.claims import scan_text
from radmiss.config import LIVE_FACTORS_SUBTITLE, LIVE_MISS_SUBTITLE, QUESTION


def test_question_and_bans() -> None:
    assert scan_text(QUESTION) == []
    assert scan_text(LIVE_MISS_SUBTITLE) == []
    assert scan_text(LIVE_FACTORS_SUBTITLE) == []
    assert "NDJFM" in LIVE_MISS_SUBTITLE
    assert "0.391 vs 0.375" in LIVE_FACTORS_SUBTITLE
    assert "not a jump" in LIVE_FACTORS_SUBTITLE
    assert "winter" in QUESTION.lower()
    assert "miss_water" in scan_text("miss map is water")
    assert "gaugecorr_indep" in scan_text("GaugeCorr is independent")
    assert "fixture_rescues" in scan_text("fixture skill rescues live")
    assert "inches_product" in scan_text("inches RMSE is the product")
