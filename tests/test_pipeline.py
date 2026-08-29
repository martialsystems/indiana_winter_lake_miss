# Copyright (c) 2026 Martial Systems LLC

from pathlib import Path

from radmiss.config import QUESTION
from radmiss.errors import FigureCapError
from radmiss.figure import _cap
from radmiss.pipeline import stage0_fixture


def test_fixture_two_figures(tmp_path: Path) -> None:
    report = stage0_fixture(tmp_path)
    assert report["question"] == QUESTION
    assert report["figures"] == ["miss_map.png", "miss_factors.png"]
    assert (tmp_path / "miss_map.png").is_file()
    assert (tmp_path / "miss_factors.png").is_file()
    assert report["units"] == "miss rate"
    assert report["p_sfha_feature"] is False


def test_third_figure_refused() -> None:
    try:
        _cap(3)
        raise AssertionError("cap allowed 3")
    except FigureCapError:
        pass
