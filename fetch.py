"""Download fund sizes from ProShares and prices from Yahoo into data/."""
from concurrent.futures import ThreadPoolExecutor

from study import FUNDS
from yahoo import fetch, get

if __name__ == "__main__":
    base = "https://accounts.profunds.com/etfdata/ByFund"
    with ThreadPoolExecutor(4) as pool:
        jobs = [pool.submit(get, f"{base}/{fund}-historical_nav.csv", f"{fund}.csv") for fund in FUNDS]
        jobs += [pool.submit(fetch, "QQQ", "QQQ"), pool.submit(fetch, "QQQ", "QQQ_hourly", "1h")]
        [job.result() for job in jobs]
