import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.services.analytics import classify_trend, compute_trend_score  # noqa: E402


def test_trend_score_weights_sum_to_configured_total():
    score = compute_trend_score(
        volume_growth=1.0, engagement_growth=1.0, unique_author_growth=1.0, cross_platform_spread=1.0
    )
    assert abs(score - 1.0) < 1e-9


def test_trend_score_zero_growth_is_zero():
    score = compute_trend_score(0, 0, 0, 0)
    assert score == 0


def test_classify_trend_rising():
    assert classify_trend(score=0.4, volume_growth=0.3) == "RISING"


def test_classify_trend_declining():
    assert classify_trend(score=-0.3, volume_growth=-0.5) == "DECLINING"


def test_classify_trend_emerging_requires_high_volume_growth_and_score():
    assert classify_trend(score=0.6, volume_growth=0.8) == "EMERGING"


def test_classify_trend_stable_default():
    assert classify_trend(score=0.05, volume_growth=0.05) == "STABLE"


def test_epsilon_protection_against_div_by_zero():
    from app.services.analytics import EPSILON
    growth = (10 - 0) / (0 + EPSILON)
    assert growth > 0  # must not raise ZeroDivisionError
