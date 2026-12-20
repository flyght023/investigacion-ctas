"""Deterministic synthetic market tape. Use solely to exercise the engines."""
from pathlib import Path
import numpy as np
import pandas as pd


def generate(directory):
    directory = Path(directory)
    directory.mkdir(parents=True, exist_ok=True)
    generator = np.random.default_rng(20261220)
    dates = pd.bdate_range("2017-01-02", periods=1000, name="date")
    names = ["EQ", "BOND", "FX", "METAL", "ENERGY"]
    sectors = ["equity", "rates", "fx", "metals", "energy"]
    raw_factors, rows = {}, []
    cash = pd.Series(0.00006, index=dates, name="cash")
    time = np.arange(len(dates))
    for j, (name, sector) in enumerate(zip(names, sectors)):
        price = 200 + np.cumsum(
            generator.normal(0, 0.6 + j * 0.09, len(dates)) + 0.5 * np.sin(time / 34 + j)
        )
        gap = generator.normal(0, 0.10, len(dates))
        raw_factors[name] = pd.Series(price, index=dates).pct_change().fillna(0)
        extended = pd.bdate_range(dates[0], periods=len(dates) + 150)
        for i, date in enumerate(dates):
            start = i // 70 + 1
            for delivery in range(start, start + 2):
                settlement = price[i] + delivery * 2.0
                opening = (price[i - 1] if i else price[i]) + delivery * 2 + gap[i]
                rows.append([
                    date, name, sector, f"{name}{delivery:02}", "", extended[delivery * 70 - 1],
                    opening, max(opening, settlement) + 0.3, min(opening, settlement) - 0.3,
                    settlement, 1_000 - (delivery - start) * 100, 25 + j * 5, 0.01,
                    0.92 if name != "BOND" else 1.0, 500 + j * 170,
                ])
    x = pd.DataFrame(raw_factors, index=dates)
    x.to_csv(directory / "factors.csv")
    basket = np.array([0.3, -0.2, 0.1, 0.12, -0.08])
    moving = 0.10 * np.sin(time[:, None] / 150 + np.arange(len(names)))
    target = (x.to_numpy() * (basket + moving)).sum(axis=1)
    target += generator.normal(0, 0.00045, len(dates))
    total = (1 + target) * (1 + cash) - 1
    pd.DataFrame({"total": total, "cash": cash}).to_csv(directory / "target.csv")
    cash.to_frame().to_csv(directory / "cash.csv")
    pd.DataFrame(rows, columns=[
        "date", "market", "sector", "contract", "first_notice", "last_trade", "open", "high",
        "low", "settle", "volume", "multiplier", "tick", "fx", "margin",
    ]).to_csv(directory / "contracts.csv", index=False)


if __name__ == "__main__":
    import sys
    generate(sys.argv[1] if len(sys.argv) > 1 else "data/demo")
