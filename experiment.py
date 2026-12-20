"""Run a predeclared expanding top-down selection with frozen final holdout."""
import argparse
from itertools import product
from pathlib import Path
import numpy as np
import pandas as pd
from analytics import block_bootstrap, report
from data_loader import dated_csv, read_config, read_returns
from top_down import replicate


def check(x, y, settings, boundaries, universe_sizes):
    if len(boundaries) < 3 or sorted(set(boundaries)) != list(boundaries):
        raise ValueError("Indique al menos tres fechas distintas y crecientes")
    training_start, holdout = boundaries[0], boundaries[-1]
    y = y.loc[:x.index[-1]].copy()
    y.loc[y.index < training_start, "total"] = np.nan
    paths, scores = {}, []
    for method, window, size, rebalance in product(
        ("ols", "ridge", "elastic_net", "kalman", "ensemble"),
        (10, 15, 20, 30, 40, 60, 90, 120, 180, 252), universe_sizes, (1, 3, 5, 10, 21),
    ):
        if method == "ols" and window <= size:
            continue
        key = f"{method}-{window}-{size}-{rebalance}"
        model = {**settings, "method": method, "window": window, "rebalance": rebalance}
        try:
            result, _ = replicate(x.iloc[:, :size], y, model)
        except (ValueError, np.linalg.LinAlgError) as error:
            scores.append({"candidate": key, "reason": str(error)})
            continue
        yearly = []
        for start, stop in zip(boundaries[1:-1], boundaries[2:]):
            fold = result.loc[(result.index >= start) & (result.index < stop)]
            fold = fold[["replica", "benchmark"]].dropna()
            if len(fold) < 60 or fold.index[0] != x.index[x.index.searchsorted(start)]:
                break
            err = fold.replica - fold.benchmark
            yearly.append(err.std() * np.sqrt(252))
        if len(yearly) == len(boundaries) - 2:
            scores.append({"candidate": key, "median_validation_te": np.median(yearly),
                           "worst_validation_te": max(yearly), "validation_folds": len(yearly)})
            paths[key] = result
        else:
            scores.append({"candidate": key, "reason": "Historial de validación insuficiente"})
    leaderboard = pd.DataFrame(scores)
    if not paths:
        return leaderboard, None, None
    ranked = leaderboard.dropna(subset=["median_validation_te"]).sort_values(
        ["median_validation_te", "worst_validation_te", "candidate"]
    )
    best = ranked.iloc[0].candidate
    final = paths[best].loc[holdout:]
    return leaderboard, best, final


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--factors", required=True)
    parser.add_argument("--target", required=True)
    parser.add_argument("--boundaries", nargs="+", required=True, help="warm-up, inicios de bloques, holdout")
    parser.add_argument("--out", required=True)
    parser.add_argument("--config", default="config.yaml")
    parser.add_argument("--sizes", nargs="+", type=int, default=[5, 10, 15, 20, 30, 50, 80])
    args = parser.parse_args()
    x = read_returns(args.factors)
    y = dated_csv(args.target)
    for column in ("total", "cash"):
        y[column] = pd.to_numeric(y[column])
    dates = pd.to_datetime(args.boundaries)
    sizes = [size for size in args.sizes if 1 <= size <= x.shape[1]]
    if not sizes or dates[-1] > x.index[-1]:
        raise ValueError("Sin tamaños de universo admisibles o sin fechas fuera de muestra")
    destination = Path(args.out)
    destination.mkdir(parents=True, exist_ok=True)
    scores, best, final = check(x, y, read_config(args.config)["top_down"], dates, sizes)
    scores.to_csv(destination / "candidate_log.csv", index=False)
    if best is None or final.benchmark.notna().sum() < 60:
        raise ValueError("No hay candidato comparable o el holdout tiene menos de 60 observaciones")
    final.to_csv(destination / "holdout.csv")
    report(final).rename(best).to_csv(destination / "holdout_metrics.csv")
    block_bootstrap(final).to_csv(destination / "holdout_bootstrap.csv")
