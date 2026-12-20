"""Compare fixed, equal-risk and stacked allocations on a common daily calendar."""
import argparse
from pathlib import Path
import pandas as pd
from analytics import report
from data_loader import read_returns


def compare(daily, cost_bps=0.0):
    required = ["top", "trend", "cash"]
    if any(field not in daily for field in required):
        raise ValueError("Faltan retornos top, trend o efectivo")
    core = [field for field in ("stocks", "bonds", "world", "sp500") if field in daily]
    daily = daily[required + core].dropna()
    if len(daily) < 253:
        raise ValueError("Se necesitan al menos 253 observaciones comunes")
    vol = daily[["top", "trend"]].rolling(252).std().shift()
    a = vol.trend / (vol.top + vol.trend).replace(0, float("nan"))
    result = pd.DataFrame(index=daily.index)
    for weight in (0.25, 0.50, 0.75):
        result[f"cta_{int(weight * 100)}pct_top"] = weight * daily.top + (1 - weight) * daily.trend
    result["cta_equal_risk"] = a * daily.top + (1 - a) * daily.trend
    bases = {field: daily[field] for field in ("world", "sp500") if field in daily}
    if "stocks" in daily and "bonds" in daily:
        bases["60_40"] = 0.60 * daily.stocks + 0.40 * daily.bonds
    for name, base in bases.items():
        result[name] = base
        for sleeve in (0.25, 0.50, 0.75):
            label = f"{name}_{int(sleeve * 100)}"
            result[label + "_replacement"] = (1 - sleeve) * base + sleeve * result.cta_50pct_top
            overlay = sleeve * (result.cta_50pct_top - daily.cash - cost_bps / 2520000)
            result[label + "_stacked"] = base + overlay
    common = result.dropna()
    metrics = pd.DataFrame({
        name: report(pd.DataFrame({"replica": common[name], "cash": daily.cash.loc[common.index]}))
        for name in common
    }).T
    risk = pd.DataFrame({
        "rolling_cor_63": daily.top.rolling(63).corr(daily.trend),
        "rolling_cor_252": daily.top.rolling(252).corr(daily.trend),
        "equal_risk_top_weight": a,
    })
    return result, metrics, risk


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("returns", help="CSV date,top,trend,cash[,stocks,bonds,world,sp500]")
    parser.add_argument("--cost-bps", type=float, default=0.0,
                        help="Coste anual incremental del stack, en pb")
    parser.add_argument("--out", required=True)
    args = parser.parse_args()
    output_dir = Path(args.out)
    output_dir.mkdir(parents=True, exist_ok=True)
    for filename, result in zip(("daily", "metrics", "rolling"),
                                compare(read_returns(args.returns), args.cost_bps)):
        result.to_csv(output_dir / f"{filename}.csv")
