"""Reproduce the audited monthly USD class statistics and illustrative capital model."""
import math
from pathlib import Path
import numpy as np
import pandas as pd
from analytics import drawdown, report
from data_loader import dated_csv

PUBLICATION = "data/mulvaney_usd_published_annual.csv"
TRACK = "data/mulvaney_usd_2002_2022.csv"


def track_record(out):
    data = dated_csv(TRACK).rename(columns={"total": "replica"})
    r = data.replica
    expected = pd.date_range("2002-03-31", "2022-01-31", freq="ME", name="date")
    if not r.index.equals(expected):
        raise ValueError("La muestra publicada debe contener 239 meses consecutivos")
    annual = (1 + r).groupby(r.index.year).prod() - 1
    published = pd.read_csv(PUBLICATION).set_index("year").published
    crosscheck = pd.concat([annual.rename("compounded"), published], axis=1)
    crosscheck["rounding_error_bps"] = (crosscheck.compounded - crosscheck.published) * 10000
    if crosscheck.rounding_error_bps.abs().max() > 5:
        raise ValueError("Verificar transcripción o redondeo de rentabilidades")
    crosscheck.to_csv(out / "mulvaney_annual_reconciliation.csv")
    dd = drawdown(r)
    metrics = report(data, periods=12).rename(
        index={"sharpe_excess": "sharpe_rf_zero", "sortino_excess": "sortino_rf_zero"}
    )
    high = ((1 + r).cumprod()).loc[:dd.idxmin()].idxmax()
    later = dd.loc[dd.idxmin():]
    recovery = later[later == 0].index.min()
    peak_vol = r.rolling(12).std() * np.sqrt(12)
    best = r.nlargest(10)
    metrics = pd.concat([metrics, pd.Series({
        "growth_of_one": (1 + r).prod(), "positive_month_share": (r > 0).mean(),
        "max_drawdown_peak": high.date(), "max_drawdown_trough": dd.idxmin().date(),
        "max_drawdown_recovery": recovery.date() if pd.notna(recovery) else "",
        "best_month": r.max(), "worst_month": r.min(),
        "max_12m_annualized_vol": peak_vol.max(),
        "tail_ratio_95_05": r.quantile(0.95) / abs(r.quantile(0.05)),
        "best_10_months_share_of_stated_net_log_growth": np.log1p(best).sum() / np.log1p(r).sum(),
        "cagr_when_best_10_months_replaced_by_zero": np.expm1(
            (np.log1p(r).sum() - np.log1p(best).sum()) * 12 / len(r)
        ),
    })])
    metrics.to_csv(out / "mulvaney_usd_metrics.csv", header=["value"])

    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig, axes = plt.subplots(3, 1, figsize=(10, 8), sharex=True)
    (1 + r).cumprod().plot(ax=axes[0], logy=True, color="#164a5c")
    axes[0].set_ylabel("Valor de 1 USD · log")
    dd.mul(100).plot.area(ax=axes[1], color="#ac513d", alpha=0.85)
    axes[1].set_ylabel("Drawdown (%)")
    peak_vol.mul(100).plot(ax=axes[2], color="#326652")
    axes[2].set_ylabel("Vol. 12 meses (%)")
    fig.suptitle("Mulvaney Global Markets Fund · clase USD · marzo 2002 a enero 2022")
    fig.tight_layout()
    fig.savefig(out / "mulvaney_usd_history.png", dpi=165)
    plt.close(fig)


def published_comparison(out):
    dbmf = dated_csv("data/dbmf_usd_2019_2026.csv").total.rename("DBMF")
    if len(dbmf) != 88 or dbmf.index[0] != pd.Timestamp("2019-06-30"):
        raise ValueError("Verificar el primer mes completo de DBMF")
    mulvaney = dated_csv(TRACK).total.rename("Mulvaney_USD")
    overlap = pd.concat([dbmf, mulvaney], axis=1, join="inner").dropna().sort_index()
    if len(overlap) != 32:
        raise ValueError("Intervalo común inesperado de clases USD")
    overlap.to_csv(out / "dbmf_mulvaney_common_months.csv")
    comparison = report(overlap.rename(columns={"DBMF": "replica", "Mulvaney_USD": "benchmark"}),
                        periods=12)
    comparison.to_csv(out / "dbmf_mulvaney_common_metrics.csv", header=["value"])
    weights = pd.read_csv("data/dbmf_holdings_2026_09_30.csv").set_index("market").notional_pct_nav
    futures = weights.drop("Treasury_Bill")
    summary = pd.Series({
        "gross_futures_pct_nav": futures.abs().sum(),
        "signed_futures_pct_nav": futures.sum(),
        "rates_face_exposure_pct_nav": futures.loc[["US2Y", "US10Y", "US30Y"]].sum(),
        "cash_bills_pct_nav": weights.loc["Treasury_Bill"],
    })
    summary.to_csv(out / "dbmf_holdings_snapshot_summary.csv", header=["value"])


def capital_table(out):
    # USD contract inputs, solely for a controlled sensitivity exercise.
    contracts = pd.DataFrame([
        ("MES", "equity", 5, 6000, 0.25, 160, 1700, 4),
        ("MGC", "metals", 10, 3000, 0.10, 120, 1300, 5),
        ("MCL", "energy", 100, 70, 0.01, 8, 900, 12),
        ("M6E", "fx", 12500, 1.10, 0.0001, 0.04, 360, 4),
    ], columns=["contract", "sector", "multiplier", "reference_price_usd", "tick",
                "stop_distance_points", "assumed_margin_usd", "annual_rolls"])
    fx = 0.92
    contracts["notional_eur"] = contracts.multiplier * contracts.reference_price_usd * fx
    contracts["tick_eur"] = contracts.multiplier * contracts.tick * fx
    contracts["stop_eur"] = contracts.multiplier * contracts.stop_distance_points * fx
    contracts["margin_eur"] = contracts.assumed_margin_usd * fx
    contracts["min_capital_at_0_50pct_eur"] = contracts.stop_eur / 0.005
    contracts["cost_per_side_eur"] = 1.5 + contracts.tick_eur
    contracts.to_csv(out / "capital_contracts.csv", index=False, float_format="%.4f")
    rows = []
    for capital in [10000, 25000, 50000, 100000, 250000, 500000, 1000000]:
        n = contracts.stop_eur.map(lambda risk: math.floor(capital * 0.005 / risk))
        margin = (n * contracts.margin_eur).sum()
        # One entry and exit plus each roll's two executions per continuously held unit.
        cost = (n * 2 * (1 + contracts.annual_rolls) * contracts.cost_per_side_eur).sum()
        residual = (0.005 * capital - n * contracts.stop_eur).sum() / (0.02 * capital)
        rows.append([capital, *n, margin, 2 * margin, cost, 10000 * cost / capital, residual])
    results = pd.DataFrame(rows, columns=[
        "capital_eur", *contracts.contract, "margin_eur", "margin_2x_eur",
        "annual_cost_eur", "annual_cost_bps", "unused_initial_risk_fraction",
    ])
    results.to_csv(out / "capital_scenarios.csv", index=False, float_format="%.4f")
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig, axes = plt.subplots(2, 1, figsize=(9, 6), sharex=True)
    label = results.capital_eur.map(lambda value: f"{value:,}".replace(",", " "))
    axes[0].plot(label, 100 * results.unused_initial_risk_fraction, "o-", color="#164a5c")
    axes[0].set_ylabel("Presupuesto sin usar (%)")
    axes[1].plot(label, results.annual_cost_bps, "o-", color="#ac513d")
    axes[1].set_ylabel("Coste anual (pb)")
    axes[1].set_xlabel("Patrimonio (EUR)")
    fig.suptitle("Sensibilidad al patrimonio · cuatro microfuturos · ejemplo")
    fig.tight_layout()
    fig.savefig(out / "capital_sensitivity.png", dpi=150)
    plt.close(fig)


if __name__ == "__main__":
    destination = Path("resultados")
    destination.mkdir(exist_ok=True)
    capital_table(destination)
    track_record(destination)
    published_comparison(destination)
