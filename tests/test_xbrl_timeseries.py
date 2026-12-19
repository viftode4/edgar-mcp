"""Tests for XBRL time-series extraction against a real Apple capture.

The fixture is the us-gaap NetIncomeLoss USD facts from the SEC companyfacts
API for CIK 320193 (10-K and 10-Q forms only), fetched unmodified.
"""

from __future__ import annotations

import json
from pathlib import Path

from edgar_mcp.parsers.xbrl import extract_timeseries

FIXTURE = Path(__file__).parent / "fixtures" / "aapl_netincomeloss_usd.json"

# Nine-month YTD net income ending 2025-06-28 (USD). Before the fix this was
# labelled as the 2026-Q3 quarter because it shares the quarter's end date.
NINE_MONTH_YTD_2025 = 84_544_000_000.0


def _series(periods: int = 50) -> list:
    concept = json.loads(FIXTURE.read_text())
    _, obs = extract_timeseries(concept, periods)
    return obs


def test_ytd_durations_are_not_labelled_as_quarters() -> None:
    assert all(o.value != NINE_MONTH_YTD_2025 for o in _series())


def test_one_observation_per_label() -> None:
    labels = [o.period for o in _series()]
    assert len(labels) == len(set(labels))


def test_fy_label_uses_latest_fiscal_year_end() -> None:
    fy2025 = [o for o in _series() if o.period == "FY2025"]
    assert len(fy2025) == 1
    assert fy2025[0].end_date.isoformat() == "2025-09-27"
