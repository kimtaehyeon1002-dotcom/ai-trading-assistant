"""config/allocation.py 값의 정합성(design/32). 로직이 아니라 설정 실수를 막는 검사."""
from config import allocation as a


def test_bucket_weights_sum_to_100():
    assert sum(b.weight for b in a.BUCKETS) == 100


def test_core_sleeves_sum_to_100():
    assert sum(s.weight for s in a.CORE_SLEEVES) == 100


def test_sleeve_keys_unique():
    keys = [s.key for s in a.CORE_SLEEVES]
    assert len(keys) == len(set(keys))


def test_every_account_in_exactly_one_bucket():
    seen = [acc for b in a.BUCKETS for acc in b.accounts]
    assert sorted(seen) == sorted(a.ACCOUNT_ROLES)


def test_core_is_algorithm_satellite_is_human():
    assert a.CORE.managed_by == "algorithm"
    assert a.SATELLITE.managed_by == "human"


def test_safety_values_sane():
    assert 0 < a.SAFETY.max_order_pct_of_total <= 100
    assert a.SAFETY.halt_on_daily_drop_pct < 0
    assert 0 < a.REBALANCE.band_pp < 50
    assert a.ROLLOUT.paper_weeks >= 1
