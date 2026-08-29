# Copyright (c) 2026 Martial Systems LLC
"""Four refuse laws. Verify-before-done is the finish gate."""

from __future__ import annotations

from typing import Any


def laws() -> list[dict[str, Any]]:
    from missforge.graphs.claim_bans import build_graph as claim_bans
    from missforge.graphs.fetch_radar_only import build_graph as fetch_radar
    from missforge.graphs.no_p_sfha import build_graph as no_p_sfha
    from missforge.graphs.spatial_split import build_graph as spatial_split

    return [
        {
            "id": "miss.no_p_sfha",
            "build": no_p_sfha,
            "state": {
                "p_sfha_feature": False,
                "p_sfha_label": False,
                "p_sfha_figure": False,
                "p_sfha_import": False,
            },
            "allow_decisions": ["allow"],
        },
        {
            "id": "miss.spatial_split",
            "build": spatial_split,
            "state": {
                "spatial_ok": True,
                "station_leak": False,
                "random_split": False,
                "august_2026_in_train": False,
                "jja_in_pack": False,
                "gauge_as_feature": False,
            },
            "allow_decisions": ["allow"],
        },
        {
            "id": "miss.fetch_radar_only",
            "build": fetch_radar,
            "state": {
                "cocorahs_ok": True,
                "mrms_ok": True,
                "product_is_radar_only": True,
                "product_is_gauge_corr": False,
                "substitute_prism": False,
                "substitute_stageiv": False,
            },
            "allow_decisions": ["allow"],
        },
        {
            "id": "miss.claim_bans",
            "build": claim_bans,
            "state": {
                "miss_as_water": False,
                "amount_as_product": False,
                "flood_warning": False,
                "gaugecorr_independent": False,
                "n_figures": 2,
            },
            "allow_decisions": ["allow"],
        },
    ]
