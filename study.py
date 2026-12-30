"""How much must leveraged Nasdaq-100 funds trade at the close, and does it move the price?

A fund that promises L times the day's return has to end every day with L
dollars of exposure per dollar of assets. After a day's return r it is off by
    trade = L * (L - 1) * assets * r
which is positive on up days and negative on down days for every leveraged AND
every inverse fund, so all of them push the same way.
"""
import json

import pandas as pd
import statsmodels.api as sm

from yahoo import DATA, load

FUNDS = {"TQQQ": 3, "QLD": 2, "SQQQ": -3, "QID": -2, "PSQ": -1}
LAST_DAY = "2026-12-29"


def required_trade(leverage, assets, day_return):
    """Dollars of index exposure the fund must buy (+) or sell (-) at the close."""
    return leverage * (leverage - 1) * assets * day_return


def load_funds(index_return):
    trade, new_money, per_percent, tracking = {}, {}, {}, {}
    for fund, leverage in FUNDS.items():
        table = pd.read_csv(DATA / f"{fund}.csv")
        table.index = pd.to_datetime(table["Date"])
        table = table.sort_index().loc[:LAST_DAY]
        assets, nav = table["Assets Under Management"], table["NAV"]
        r = index_return.reindex(table.index)
        trade[fund] = required_trade(leverage, assets.shift(1), r)
        per_percent[fund] = required_trade(leverage, assets, 0.01)
        new_money[fund] = leverage * (assets / nav).diff() * nav   # exposure from investors joining or leaving
        tracking[fund] = round(float((table["NAV Change (%)"] / 100).loc["2016":].corr(leverage * r.loc["2016":])), 4)
    return pd.DataFrame(trade), pd.DataFrame(new_money), pd.DataFrame(per_percent), tracking


def slope(y, x, lags):
    q = pd.concat([y.rename("y"), x.rename("x")], axis=1, sort=True).dropna()
    fit = sm.OLS(q.y, sm.add_constant(q.x)).fit(cov_type="HAC", cov_kwds={"maxlags": lags})
    low, high = fit.conf_int().loc["x"]
    return {"n": len(q), "slope": round(fit.params["x"], 3), "low": round(low, 3), "high": round(high, 3), "t": round(fit.tvalues["x"], 2)}


def last_half_hour(daily):
    """Return up to 15:30 and from 15:30 to the close, for each full trading day."""
    hourly = load("QQQ_hourly", daily=False).loc[:LAST_DAY + " 23:59"]
    bar = hourly[hourly.index.strftime("%H:%M") == "15:30"]
    bar.index = pd.to_datetime(bar.index.strftime("%Y-%m-%d"))
    previous = daily.close.shift(1).reindex(bar.index)
    return pd.DataFrame({"day": bar.open / previous - 1, "last": daily.close.reindex(bar.index) / bar.open - 1}).dropna()


def main():
    qqq = load("QQQ")
    trade, new_money, per_percent, tracking = load_funds(qqq.adj.pct_change())
    total, per = trade.sum(axis=1) / 1e9, per_percent.sum(axis=1) / 1e9
    late = last_half_hour(qqq)
    out = {
        "days": [str(trade.index[0].date()), str(trade.index[-1].date())],
        "tracking_correlation": tracking,
        "billion_per_1pct_move": {int(y): round(v, 2) for y, v in per.groupby(per.index.year).last().items()},
        "biggest_days_billion": {str(d.date()): [round(total[d], 1), round(float(qqq.adj.pct_change()[d]) * 100, 2)] for d in total.abs().nlargest(8).index},
        "share_cancelled_by_investors": {}, "last_half_hour": {"first_day": str(late.index[0].date())},
    }
    money = new_money.sum(axis=1) / 1e9
    for days in (1, 3, 5):
        ahead = money.rolling(days).sum().shift(-(days - 1))
        out["share_cancelled_by_investors"][days] = slope(ahead.loc["2021":], total.loc["2021":], 10)
    out["last_half_hour"]["all_days_bp_per_1pct"] = slope(late["last"] * 1e4, late.day * 100, 5)
    calm = late[late.day.abs() < late.day.abs().quantile(0.99)]
    out["last_half_hour"]["without_wildest_1pct"] = slope(calm["last"] * 1e4, calm.day * 100, 5)
    late["group"] = pd.cut(late.day * 100, [-50, -2, -1, -0.3, 0.3, 1, 2, 50], labels=["Below -2%", "-2 to -1", "-1 to -0.3", "Flat", "0.3 to 1", "1 to 2", "Above 2%"])
    groups = late.groupby("group", observed=False)["last"].agg(["count", "mean", "sem"])
    out["last_half_hour"]["groups"] = {k: {"days": int(v["count"]), "bp": round(v["mean"] * 1e4, 1), "se": round(v["sem"] * 1e4, 1)} for k, v in groups.iterrows()}
    json.dump(out, open("results.json", "w"), indent=1)
    print(json.dumps(out, indent=1))
    return total, per, out


if __name__ == "__main__":
    main()
