"""Compare predeclared trend variants with a monthly benchmark and frozen holdout."""
import argparse
from itertools import product
from pathlib import Path
import numpy as np
import pandas as pd
from analytics import drawdown, report
from continuous_contracts import markets
from data_loader import dated_csv, read_config, read_returns
from futures_data import read_futures
from trend import simulate


def monthly(daily):
    return (1 + daily).resample("ME").prod(min_count=1) - 1


def score(pair):
    delta = pair.replica - pair.benchmark
    tracking = delta.std() * np.sqrt(12)
    gap = abs(drawdown(pair.replica).min() - drawdown(pair.benchmark).min())
    skew_gap = abs(pair.replica.skew() - pair.benchmark.skew())
    return tracking + 0.2 * gap + 0.02 * skew_gap, tracking, skew_gap


def calibrate(tape, cash, benchmark, config, train_end, holdout, horizons):
    if train_end >= holdout:
        raise ValueError("El corte inicial debe ser anterior al holdout")
    records, selected, stored = [], None, {}
    validation_index = benchmark.loc[
        (benchmark.index >= train_end) & (benchmark.index < holdout)
    ].dropna().index
    if len(validation_index) < 20:
        raise ValueError("Se necesitan al menos 20 meses objetivo en validación")
    for entry, stop, tranches, credit in product(
        horizons, ("atr", "probabilistic"), (1, 4), (0.0, 0.5),
    ):
        if tranches == 1 and credit:
            continue
        key = f"{entry}-{stop}-{tranches}-{credit}"
        settings = {**config["trend"], "entry": entry, "exit": max(10, entry * 2 // 5),
                    "stop_model": stop, "max_tranches": tranches, "profit_credit": credit}
        result, _, _, _ = simulate(tape, cash, config["capital_eur"], settings)
        grouped = monthly(result.replica)
        # Exclude first/last partial month when supplied tape begins/ends mid-month.
        grouped = grouped.iloc[1:-1]
        pair = pd.concat([grouped.rename("replica"), benchmark.rename("benchmark")], axis=1)
        pair = pair.dropna()
        fold = pair.reindex(validation_index).dropna()
        if len(fold) != len(validation_index):
            records.append([key, np.nan, np.nan, np.nan, len(fold)])
            continue
        loss, tracking, skew = score(fold)
        records.append([key, loss, tracking, skew, len(fold)])
        stored[key] = pair
        if selected is None or loss < selected[0]:
            selected = (loss, key)
    log = pd.DataFrame(records, columns=["configuration", "loss", "tracking_error",
                                         "skew_gap", "months_in_validation"])
    if selected is None:
        return log, None, pd.DataFrame()
    _, winner = selected
    final = stored[winner].loc[holdout:]
    return log, winner, final


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--contracts", required=True)
    parser.add_argument("--cash", required=True)
    parser.add_argument("--benchmark", required=True, help="CSV mensual date,total de la misma divisa")
    parser.add_argument("--validation-start", required=True)
    parser.add_argument("--holdout-start", required=True)
    parser.add_argument("--horizons", nargs="+", type=int, default=[120, 200, 300])
    parser.add_argument("--out", required=True)
    parser.add_argument("--config", default="config.yaml")
    args = parser.parse_args()
    settings = read_config(args.config)
    data = markets(read_futures(args.contracts), settings["trend"]["roll_days"])
    cash = read_returns(args.cash)["cash"]
    benchmark = dated_csv(args.benchmark)["total"]
    if not benchmark.index.is_month_end.all():
        raise ValueError("El benchmark debe estar fechado a fin de mes")
    output = Path(args.out)
    output.mkdir(parents=True, exist_ok=True)
    table, key, holdout = calibrate(
        data, cash, benchmark, settings, pd.Timestamp(args.validation_start),
        pd.Timestamp(args.holdout_start), args.horizons,
    )
    table.to_csv(output / "variant_log.csv", index=False)
    if key is None or len(holdout) < 12:
        raise ValueError("Historial común o holdout insuficiente")
    holdout.to_csv(output / "holdout_monthly.csv")
    report(holdout, periods=12).rename(key).to_csv(output / "holdout_metrics.csv")
