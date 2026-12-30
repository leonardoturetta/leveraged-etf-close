# How much do leveraged ETFs have to trade at the close?

By Leonardo Turetta

A fund that promises three times the Nasdaq-100's daily return has to reset its exposure every evening. It must buy after up days and sell after down days, and everyone knows roughly how much. I measured the size of that trade for five funds, then checked whether it pushes prices in the last half hour.

**Result: the trade has grown from $0.07 billion to $2.5 billion per 1% move since 2010. I see no sign of it pushing the last half hour.**

![Required trading per 1% move, by year](charts/growth.png)

## The formula

    trade = L × (L − 1) × fund size × day's return

L is the fund's multiple. For a 3x fund, L × (L − 1) is 6. For a −3x fund it is 12. Both are positive, so **bull and bear funds push the same way** instead of cancelling out.

## What I found

**The biggest days are huge.** On 9 April 2025 the Nasdaq-100 rose 12% and the five funds needed about $18 billion of extra exposure. On 5 November 2026 it fell 6.5% and they had to shed about $16 billion.

![Required trading each day](charts/daily.png)

**Investors cancel part of it.** People take money out of these funds after gains and add it after losses. Since 2021 that has offset about 13% of the trade on the same day and 29% within five days.

**The close doesn't follow.** For each 1% the Nasdaq-100 had moved by 15:30, the last half hour moved -0.3 basis points (95% range: -2.7 to +2.2). A push large enough to matter would show up as a rising line below.

![Last half hour by the day's move](charts/last_half_hour.png)

On days up 1 to 2%, the last half hour fell 8 basis points on average. That is the opposite of a push. It is also one group out of seven, so I wouldn't trade on it.

A 2026 paper by Yinhong Zhao argues that funds like these made Korean stocks swing much more. The Nasdaq-100 is far bigger and easier to trade, which may be why I don't see the same here.

## What to be careful about

- Only ProShares' five Nasdaq-100 funds are counted. Other issuers would make the total larger.
- The formula gives what a fund must do by the close. Its banks can trade earlier in the day, or net it against other clients.
- Free half-hour prices only go back to February 2024: 722 full trading days.
- Price moves inside the closing auction itself are not visible in this data.

## Run it

```bash
pip install -r requirements.txt
python fetch.py    # download fund sizes and prices
python charts.py   # run the study, save results.json and the charts
pytest             # 5 tests
```

Yahoo only keeps about three years of hourly prices, so a later rerun will cover different days in the last-half-hour test.

Paper: Yinhong Zhao, [*Preying on Leveraged ETFs*](https://arxiv.org/abs/2608.03703), 2026.
