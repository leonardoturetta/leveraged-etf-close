import pandas as pd

from study import FUNDS, required_trade, slope


def rebalance_by_hand(leverage, assets, r):
    """Follow the fund through the day instead of using the formula."""
    exposure = leverage * assets * (1 + r)
    assets_after = assets * (1 + leverage * r)
    return leverage * assets_after - exposure


def test_formula_matches_a_fund_followed_by_hand():
    for leverage in FUNDS.values():
        for r in (-0.07, -0.01, 0.0, 0.004, 0.05):
            assert abs(required_trade(leverage, 100.0, r) - rebalance_by_hand(leverage, 100.0, r)) < 1e-9


def test_leveraged_and_inverse_funds_push_the_same_way():
    for leverage in FUNDS.values():
        assert required_trade(leverage, 100, 0.01) > 0 > required_trade(leverage, 100, -0.01)


def test_plain_fund_never_has_to_trade():
    assert required_trade(1, 100, 0.03) == 0


def test_known_size():
    # $100 in a 3x fund, index up 1%: 3 * 2 * 100 * 0.01 = $6
    assert abs(required_trade(3, 100, 0.01) - 6) < 1e-12


def test_slope_finds_a_planted_effect():
    x = pd.Series(range(100), dtype=float)
    assert abs(slope(x * 2 + (x % 3), x, 2)["slope"] - 2) < 0.01
