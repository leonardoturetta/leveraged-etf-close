"""Draw the README charts."""
import numpy as np
import pandas as pd

from study import main
from style import BLUE, INK, MUTED, ORANGE, figure, save

total, per, out = main()
SOURCE = "Data: ProShares daily fund sizes, Yahoo Finance (QQQ). Five Nasdaq-100 funds: TQQQ, QLD, SQQQ, QID, PSQ."

years = {y: v for y, v in out["billion_per_1pct_move"].items() if y >= 2010}
fig, ax = figure(f"A 1% day now forces ${years[2026]:.1f} billion of trading at the close", "Billions of dollars five Nasdaq-100 funds must trade after a 1% move, before investors join or leave")
ax.bar(list(years), list(years.values()), color=BLUE, width=0.6)
for y in (2010, 2020, 2026):
    ax.text(y, years[y] + 0.04, f"${years[y]:.2f}bn", ha="center", fontweight="bold")
ax.set_xticks(list(years)[::2])
ax.set_ylim(0, 2.9)
ax.grid(axis="y")
save(fig, "growth", SOURCE)

recent = total.loc["2020":]
fig, ax = figure("Funds buy after up days and sell after down days, in growing size", "Exposure the five funds had to buy (above zero) or sell (below zero) each day, in billions of dollars")
ax.vlines(recent.index, 0, recent.where(recent > 0), color=BLUE, lw=0.8)
ax.vlines(recent.index, 0, recent.where(recent < 0), color=ORANGE, lw=0.8)
ax.axhline(0, color=MUTED, lw=1)
for day in (recent.idxmax(), recent.idxmin()):
    up = recent[day] > 0
    ax.annotate(f"{day:%-d %b %Y}\n{'+' if up else '-'}${abs(recent[day]):.1f}bn", (day, recent[day]), xytext=(8, 0), textcoords="offset points", ha="left", va="top" if up else "bottom", fontweight="bold", fontsize=11)
ax.set_xlim(recent.index[0] - pd.Timedelta(days=60), recent.index[-1] + pd.Timedelta(days=270))
ax.grid(axis="y")
save(fig, "daily", SOURCE)

g = out["last_half_hour"]["groups"]
fig, ax = figure("The last half hour does not follow the day's move", "Average QQQ return from 15:30 to the close, in basis points, by how the day had gone until 15:30")
x = np.arange(len(g))
ax.errorbar(x, [v["bp"] for v in g.values()], yerr=[1.96 * v["se"] for v in g.values()], fmt="o", ms=11, color=BLUE, mec="white", mew=2, elinewidth=2)
ax.axhline(0, color=MUTED, lw=1)
ax.set_xticks(x, [f"{k}\n{v['days']} days" for k, v in g.items()])
ax.grid(axis="y")
save(fig, "last_half_hour", "Data: Yahoo Finance (QQQ hourly and daily), Feb 2024 to Dec 2026. Lines show the 95% range.")
