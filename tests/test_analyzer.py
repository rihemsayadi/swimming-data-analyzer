import sys
from pathlib import Path

import pandas as pd
import pytest


PROJECT_DIR = Path(__file__).resolve().parent.parent
SRC_DIR = PROJECT_DIR / "src"

sys.path.insert(0, str(SRC_DIR))

from analyzer import (  # noqa: E402
    calculate_metrics,
    format_pace,
    get_overall_summary,
    get_weekly_summary,
    get_session_type_summary,
    main,
    validate_data,
)


def create_valid_data() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "date": ["2026-07-01"],
            "distance_m": [2000],
            "duration_min": [40.0],
            "avg_hr": [150],
            "max_hr": [175],
            "session_type": ["Aerobic"],
            "rpe": [6],
        }
    )


def test_format_pace() -> None:
    assert format_pace(2.5) == "2:30"


def test_calculate_pace() -> None:
    data = create_valid_data()
    result = calculate_metrics(data)

    assert result.loc[0, "pace_min_per_100m"] == 2.0


def test_negative_distance_raises_error() -> None:
    data = create_valid_data()
    data.loc[0, "distance_m"] = -2000

    with pytest.raises(
        ValueError,
        match="distance values",
    ):
        validate_data(data)


def test_invalid_rpe_raises_error() -> None:
    data = create_valid_data()
    data.loc[0, "rpe"] = 12

    with pytest.raises(
        ValueError,
        match="RPE values",
    ):
        validate_data(data)


def test_max_hr_cannot_be_lower_than_avg_hr() -> None:
    data = create_valid_data()
    data.loc[0, "max_hr"] = 140

    with pytest.raises(
        ValueError,
        match="Maximum heart rate",
    ):
        validate_data(data)

@pytest.mark.parametrize("column,value,message", [
    ("distance_m", "invalid", "numeric"),
    ("duration_min", float("inf"), "finite"),
    ("date", "2026-02-30", "calendar dates"),
    ("session_type", "  ", "non-empty text"),
    ("avg_hr", 0, "Average heart-rate"),
    ("duration_min", 0, "duration values"),
    ("rpe", 0, "RPE values"),
])
def test_invalid_input(column, value, message):
    data = create_valid_data()
    data[column] = value
    with pytest.raises(ValueError, match=message):
        validate_data(data)


def test_missing_column():
    with pytest.raises(ValueError, match="Missing required columns"):
        validate_data(create_valid_data().drop(columns="distance_m"))


def test_empty_dataset():
    with pytest.raises(ValueError, match="empty"):
        validate_data(create_valid_data().iloc[0:0])


def test_missing_value():
    data = create_valid_data()
    data["avg_hr"] = float("nan")
    with pytest.raises(ValueError, match="missing values"):
        validate_data(data)


def test_pace_rounding():
    assert format_pace(1.9999) == "2:00"


def test_calculate_metrics_sorts_dates_without_mutating_input():
    first = create_valid_data()
    second = first.assign(date="2026-06-30", duration_min=36.0)
    data = pd.concat([first, second], ignore_index=True)
    result = calculate_metrics(data)
    assert result["date"].is_monotonic_increasing
    assert result["pace_min_per_100m"].tolist() == pytest.approx([1.8, 2.0])
    assert "pace_min_per_100m" not in data.columns


def test_summary_and_grouping():
    data = pd.concat([
        create_valid_data(),
        create_valid_data().assign(date="2026-07-05", distance_m=1000, duration_min=15.0),
        create_valid_data().assign(date="2026-07-06", session_type="Easy"),
    ], ignore_index=True)
    result = calculate_metrics(data)
    overall = get_overall_summary(result)
    assert overall["number_of_sessions"] == 3
    assert overall["total_distance"] == 5000
    assert overall["average_pace"] == pytest.approx((2.0 + 1.5 + 2.0) / 3)
    assert overall["fastest_pace"] == pytest.approx(1.5)
    assert get_weekly_summary(result)["total_distance_m"].tolist() == [3000, 2000]
    assert get_session_type_summary(result).set_index("session_type").loc["Aerobic", "sessions"] == 2


def test_cli_generates_outputs(tmp_path):
    csv_path = tmp_path / "sessions.csv"
    output_dir = tmp_path / "reports" / "generated"
    create_valid_data().to_csv(csv_path, index=False)

    assert main(["--input", str(csv_path), "--output", str(output_dir)]) == 0
    for name in ("pace_over_time.png", "heart_rate_vs_pace.png", "weekly_distance.png", "swimming_summary.txt"):
        assert (output_dir / name).stat().st_size > 0
    assert "Total distance: 2000 m" in (output_dir / "swimming_summary.txt").read_text()


def test_cli_missing_input(tmp_path, capsys):
    assert main(["--input", str(tmp_path / "missing.csv"), "--output", str(tmp_path / "out")]) == 1
    assert "Could not find" in capsys.readouterr().err
