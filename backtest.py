"""Run one replication experiment from the command line or from a notebook."""
import argparse
import json
from pathlib import Path
import numpy as np
import pandas as pd
from analytics import block_bootstrap, drawdown, report
from continuous_contracts import markets
from data_loader import dated_csv, download_csv, read_config, read_returns
from futures_data import read_futures
from portfolio import target_contracts
from signals import bottom_up
from top_down import replicate
from trend import simulate


def save_report(result, destination, title):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    result.to_csv(destination / "daily.csv")
    report(result).to_csv(destination / "metrics.csv", header=["value"])
    columns = ["replica", "benchmark"] if "benchmark" in result else ["replica"]
    paired = result[columns].dropna()
    fig, axes = plt.subplots(3, 1, figsize=(10, 9), sharex=True)
    (1 + paired).cumprod().plot(ax=axes[0], logy=True, title=title)
    paired.apply(drawdown).mul(100).plot(ax=axes[1], legend=False, title="Drawdown (%)")
    paired.rolling(63).std().mul(np.sqrt(252) * 100).plot(
        ax=axes[2], legend=False, title="Volatilidad anualizada, 63 sesiones (%)"
    )
    fig.tight_layout()
    fig.savefig(destination / "diagnostics.png", dpi=150)
    plt.close(fig)
    if "benchmark" in result and len(paired) >= 40:
        block_bootstrap(paired).to_csv(destination / "bootstrap.csv")
        diagnostics = pd.DataFrame({
            "correlation_63d": paired.replica.rolling(63).corr(paired.benchmark),
            "te_63d": (paired.replica - paired.benchmark).rolling(63).std() * np.sqrt(252),
        })
        if "cash" in result:
            excess = paired.replica - result.cash
            diagnostics["sharpe_excess_63d"] = (
                excess.rolling(63).mean() / excess.rolling(63).std().replace(0, np.nan)
                * np.sqrt(252)
            )
        diagnostics.to_csv(destination / "rolling.csv")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", default="config.yaml")
    commands = parser.add_subparsers(dest="command", required=True)
    top = commands.add_parser("top")
    top.add_argument("--factors", required=True)
    top.add_argument("--target", required=True)
    top.add_argument("--quotes")
    top.add_argument("--sectors", help="JSON de mercado a sector")
    top.add_argument("--out", required=True)
    trend = commands.add_parser("trend")
    trend.add_argument("--contracts", required=True)
    trend.add_argument("--cash", required=True)
    trend.add_argument("--out", required=True)
    get = commands.add_parser("download")
    get.add_argument("url")
    get.add_argument("path")
    args = parser.parse_args()
    if args.command == "download":
        download_csv(args.url, args.path)
        return
    config = read_config(args.config)
    destination = Path(args.out)
    destination.mkdir(parents=True, exist_ok=True)
    (destination / "config_used.json").write_text(json.dumps(config, indent=2), encoding="utf-8")
    if args.command == "top":
        x = read_returns(args.factors)
        y = dated_csv(args.target)
        for column in ("total", "cash"):
            y[column] = pd.to_numeric(y[column])
        sectors = None if not args.sectors else pd.Series(
            json.loads(Path(args.sectors).read_text(encoding="utf-8"))
        ).reindex(x.columns)
        if sectors is not None and sectors.isna().any():
            raise ValueError("Falta identificar el sector de algún mercado")
        bu = bottom_up(x) if config["top_down"]["method"] == "hybrid" else None
        result, weights = replicate(x, y, config["top_down"], sectors, bu)
        weights.to_csv(destination / "weights.csv")
        if args.quotes:
            rows = read_futures(args.quotes)
            tapes = markets(rows, config["trend"]["roll_days"])
            last = weights.index[-1]
            raw = pd.DataFrame([
                bars[last].raw._asdict() for name, bars in tapes.items()
                if name in weights.columns and last in bars
            ])
            if raw.empty:
                raise ValueError("Sin cotizaciones sincronizadas con la fecha de decisión")
            holdings = target_contracts(weights.iloc[-1], config["capital_eur"], raw)
            contracts = raw.set_index("market").reindex(holdings.index)["contract"]
            pd.concat([contracts, holdings], axis=1).to_csv(destination / "paper_positions.csv")
        save_report(result, destination, "Top-down · simulación por factores")
    else:
        tape = markets(read_futures(args.contracts), config["trend"]["roll_days"])
        cash = read_returns(args.cash)["cash"]
        result, trades, executions, exposure = simulate(tape, cash, config["capital_eur"], config["trend"])
        trades.to_csv(destination / "trades.csv", index=False)
        executions.to_csv(destination / "fills.csv", index=False)
        exposure.to_csv(destination / "exposure.csv", index=False)
        exposure.loc[exposure.date == exposure.date.max()].to_csv(destination / "paper_positions.csv", index=False)
        if not trades.empty:
            trades.groupby("market").pnl_eur.agg(["count", "sum", "mean"]).to_csv(
                destination / "closed_pnl_by_market.csv"
            )
        save_report(result, destination, "Trend following multifase · simulación por contrato")


if __name__ == "__main__":
    main()
