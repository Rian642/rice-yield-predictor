"""Automated functional, edge-case, and usability tests for the Option C seasonal app.py."""

from __future__ import annotations

import json
import re
import time
from pathlib import Path

from streamlit.testing.v1 import AppTest

APP_PATH = str(Path(__file__).resolve().parent.parent / "app.py")
STATS_PATH = Path(__file__).resolve().parent.parent / "artifacts" / "province_stats.json"


def _extract_yield(at: AppTest) -> float:
    text = at.metric[0].value
    match = re.search(r"([\d.]+)\s*tons/ha", text)
    assert match is not None, f"Could not parse yield from metric: {text}"
    return float(match.group(1))


def test_app_boots_cleanly():
    at = AppTest.from_file(APP_PATH, default_timeout=30)
    at.run()
    assert not at.exception
    assert len(at.sidebar.slider) == 6
    pred = _extract_yield(at)
    assert 2.0 <= pred <= 8.0


def test_slider_update_latency_and_response():
    at = AppTest.from_file(APP_PATH, default_timeout=30)
    at.run()
    assert not at.exception

    t0 = time.perf_counter()
    at.sidebar.slider[0].set_value(1800.0).run()
    at.sidebar.slider[1].set_value(400.0).run()
    at.sidebar.slider[2].set_value(5).run()
    at.sidebar.slider[3].set_value(27.5).run()
    at.sidebar.slider[4].set_value(35.0).run()
    at.sidebar.slider[5].set_value(75.0).run()
    elapsed_ms = (time.perf_counter() - t0) * 1000 / 6.0

    assert not at.exception
    pred = _extract_yield(at)
    assert 2.0 <= pred <= 8.0
    assert elapsed_ms < 500.0, f"Average slider update took {elapsed_ms:.1f} ms (>= 500 ms)"


def test_reset_to_historical_average_button():
    stats = json.loads(STATS_PATH.read_text(encoding="utf-8"))
    at = AppTest.from_file(APP_PATH, default_timeout=30)
    at.run()
    prov = at.sidebar.selectbox[0].value

    # Move sliders away from historical average
    at.sidebar.slider[0].set_value(500.0).run()
    at.sidebar.slider[1].set_value(200.0).run()
    at.sidebar.slider[2].set_value(10).run()
    at.sidebar.slider[3].set_value(31.0).run()
    at.sidebar.slider[4].set_value(38.0).run()
    at.sidebar.slider[5].set_value(62.0).run()

    # Click Reset to Historical Average (button[0])
    at.sidebar.button[0].click().run()
    assert not at.exception
    expected_wet = max(200.0, min(4000.0, round(stats[prov]["Wet_Season_Rainfall_mean"], -1)))
    expected_dry = max(20.0, min(3500.0, round(stats[prov]["Dry_Season_Rainfall_mean"], -1)))
    expected_months = max(0, min(12, int(round(stats[prov]["Dry_Months_Count_mean"]))))
    expected_avg_t = max(20.0, min(32.0, round(stats[prov]["Avg_Temperature_mean"] * 2) / 2))
    expected_max_t = max(24.0, min(40.0, round(stats[prov]["Max_Dry_Temp_mean"] * 2) / 2))
    expected_hum = max(60.0, min(95.0, round(stats[prov]["Avg_Humidity_mean"])))

    assert at.sidebar.slider[0].value == expected_wet
    assert at.sidebar.slider[1].value == expected_dry
    assert at.sidebar.slider[2].value == expected_months
    assert at.sidebar.slider[3].value == expected_avg_t
    assert at.sidebar.slider[4].value == expected_max_t
    assert at.sidebar.slider[5].value == expected_hum


def test_extreme_and_midpoint_slider_edge_cases():
    at = AppTest.from_file(APP_PATH, default_timeout=30)
    at.run()

    for wet, dry, months, avg_t, max_t, hum in [
        (200.0, 20.0, 12, 20.0, 24.0, 60.0),
        (4000.0, 3500.0, 0, 32.0, 40.0, 95.0),
        (1600.0, 1000.0, 3, 26.0, 32.0, 80.0),
    ]:
        at.sidebar.slider[0].set_value(wet)
        at.sidebar.slider[1].set_value(dry)
        at.sidebar.slider[2].set_value(months)
        at.sidebar.slider[3].set_value(avg_t)
        at.sidebar.slider[4].set_value(max_t)
        at.sidebar.slider[5].set_value(hum).run()
        assert not at.exception
        pred = _extract_yield(at)
        assert 2.0 <= pred <= 8.0


def test_rapid_province_switching():
    at = AppTest.from_file(APP_PATH, default_timeout=30)
    at.run()

    for target_prov in ["Aceh", "Kalimantan Barat", "Sulawesi Selatan", "Bali", "Papua"]:
        at.sidebar.selectbox[0].set_value(target_prov).run()
        assert not at.exception
        pred = _extract_yield(at)
        assert 2.0 <= pred <= 8.0
