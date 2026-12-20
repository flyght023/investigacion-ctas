"""Point-in-time top-down estimation from synchronous return factors."""
import numpy as np
import pandas as pd
from data_loader import target_excess
from kalman_models import DynamicBeta
from portfolio import constrain, portfolio_vol
from regression_models import fit_regression


def replicate(factors, target, settings, sectors=None, bottom_up=None):
    method = settings["method"]
    window = int(settings["window"])
    lag = int(settings["publication_lag"])
    rebalance = int(settings["rebalance"])
    if window < 3 or lag < 0 or rebalance < 1:
        raise ValueError("Revise ventana, frecuencia y retardo")
    if method == "ols" and window <= factors.shape[1]:
        raise ValueError("OLS necesita más observaciones que factores")
    alpha = float(settings["ridge"])
    l1_ratio = float(settings["l1_ratio"])
    smoothing = float(settings["turnover_smoothing"])
    half_life = settings["half_life"]
    if not (0 <= smoothing < 1 and 0 <= l1_ratio <= 1):
        raise ValueError("Parámetros de suavizado o Elastic Net fuera de rango")
    if not alpha > 0 or (half_life is not None and half_life <= 0):
        raise ValueError("Regularización y semivida deben ser positivas")
    x = factors.to_numpy(dtype=float)
    y = target_excess(target).reindex(factors.index).to_numpy()
    release = None
    if "available_date" in target:
        release = pd.to_datetime(target.available_date).reindex(factors.index)
        observed = release.notna().to_numpy()
        if (release[observed].to_numpy() < release.index[observed].to_numpy()).any():
            raise ValueError("Fecha de publicación anterior a la de valoración")
        if method in ("kalman", "ensemble") and not release[observed].is_monotonic_increasing:
            raise ValueError("El filtro requiere publicaciones en orden de valoración")
    cash = target.cash.reindex(factors.index)
    if cash.isna().any() or factors.isna().any().any():
        raise ValueError("Faltan factores o efectivo en el calendario operativo")
    dates, names = factors.index, factors.columns
    weights = pd.DataFrame(np.nan, index=dates, columns=names)
    intercepted = pd.Series(np.nan, index=dates)
    dynamic = DynamicBeta(x.shape[1], settings.get("process_variance", 0.002),
                          settings.get("observation_variance", 0.000025))
    previous = np.zeros(x.shape[1])
    first = window + lag - 1
    processed = -1
    for i, date in enumerate(dates):
        latest = i - lag
        # The optional release date is the first session whose close may use this value.
        if method in ("kalman", "ensemble"):
            while processed < latest:
                j = processed + 1
                if release is not None and np.isfinite(y[j]):
                    if pd.isna(release.iloc[j]):
                        raise ValueError("Falta fecha de disponibilidad para el filtro")
                    if release.iloc[j] > date:
                        break
                dynamic.update(x[j], y[j])
                processed = j
        if i < first or (i - first) % rebalance:
            continue
        indices = np.flatnonzero(np.isfinite(y[:latest + 1]))
        if release is not None:
            indices = indices[(release.iloc[indices] <= date).to_numpy()]
        indices = indices[-window:]
        if len(indices) < window or (method in ("kalman", "ensemble") and processed < indices[-1]):
            continue
        if method == "kalman":
            intercept, estimate = dynamic.state[0], dynamic.state[1:].copy()
        else:
            regression = "ridge" if method in ("ensemble", "hybrid") else method
            intercept, estimate = fit_regression(x[indices], y[indices], regression,
                                                alpha, l1_ratio, half_life)
            if method == "ensemble":
                _, slow = fit_regression(x[indices], y[indices], "ridge", alpha, None, None)
                estimate = (estimate + slow + dynamic.state[1:]) / 3
                intercept = np.nan
            if method == "hybrid":
                if bottom_up is None:
                    raise ValueError("El híbrido requiere pesos bottom-up fechados")
                core = bottom_up.reindex(index=dates, columns=names).iloc[i].to_numpy()
                if not np.isfinite(core).all():
                    continue
                mix = settings.get("top_down_share", 0.5)
                if not 0 <= mix <= 1:
                    raise ValueError("top_down_share fuera de rango")
                estimate = mix * estimate + (1 - mix) * core
                intercept = np.nan
        if settings["target_vol"] is not None:
            volatility = portfolio_vol(estimate, x[max(0, i - window + 1):i + 1])
            if volatility > 0:
                estimate *= settings["target_vol"] / volatility
        estimate = smoothing * previous + (1 - smoothing) * estimate
        previous = constrain(estimate, settings["asset_cap"], settings["gross_cap"],
                             sectors, settings.get("sector_cap"))
        weights.loc[date] = previous
        intercepted.loc[date] = intercept
    if not weights.notna().any().any():
        raise ValueError("No hay ventanas válidas para estimar la cartera")
    # Decision at close t, fill at close t+1, full close-to-close return booked at t+2.
    decisions = weights.ffill().fillna(0.0)
    filled = decisions.shift(1, fill_value=0)
    held = filled.shift(1, fill_value=0)
    turnover = filled.diff().fillna(0).abs().sum(axis=1)
    excess = (held * factors).sum(axis=1)
    costs = turnover * settings["cost_bps"] / 10000
    total = (1 + excess - costs) * (1 + cash) - 1
    result = pd.DataFrame({"replica": total, "benchmark": target.total.reindex(dates),
                           "cash": cash, "excess": excess, "turnover": turnover,
                           "cost": costs, "intercept": intercepted})
    return result.loc[weights.dropna().index[0]:], weights.dropna()
