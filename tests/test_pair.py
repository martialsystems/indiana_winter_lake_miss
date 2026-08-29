# Copyright (c) 2026 Martial Systems LLC

from radmiss.cocorahs import parse_csv


def test_parse_keeps_obs_hour() -> None:
    text = (
        "ObservationDate,ObservationTime,StationNumber,Latitude,Longitude,TotalPrecipAmt\n"
        "2024-08-01, 07:00 AM, IN-MD-1, 39.8, -86.1, 0.40\n"
        "2024-08-01, 05:30 AM, IN-MD-2, 39.8, -86.1, T\n"
    )
    rows = parse_csv(text)
    by = {r["station_id"]: r for r in rows}
    assert by["IN-MD-1"]["obs_hour"] == 7.0
    assert by["IN-MD-2"]["obs_hour"] == 5.5
    assert by["IN-MD-2"]["gauge_in"] == 0.0
