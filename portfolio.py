"""Portfolio constraints for research. Currency and margin are in EUR."""
import numpy as np


def constrain(weights, asset_cap, gross_cap, sectors=None, sector_cap=None):
    weights = np.clip(weights, -asset_cap, asset_cap)
    if sectors is not None and sector_cap is not None:
        sectors = np.asarray(sectors)
        for sector in np.unique(sectors):
            where = sectors == sector
            gross = np.abs(weights[where]).sum()
            if gross > sector_cap:
                weights[where] *= sector_cap / gross
    gross = np.abs(weights).sum()
    return weights * (gross_cap / gross) if gross > gross_cap else weights


def portfolio_vol(weights, daily_returns, shrinkage=0.25):
    covariance = np.atleast_2d(np.cov(daily_returns, rowvar=False, ddof=1))
    covariance = (1 - shrinkage) * covariance + shrinkage * np.diag(np.diag(covariance))
    return float(np.sqrt(max(0.0, 252 * (weights @ covariance @ weights))))


def target_contracts(weights, equity, quotes):
    """Round toward zero. fx is EUR per unit of settlement currency."""
    data = quotes.set_index("market").reindex(weights.index)
    exposure = data.settle.abs() * data.multiplier * data.fx
    if (exposure <= 0).any() or exposure.isna().any():
        raise ValueError("Nocional inválido: use un factor escalado en puntos cerca de cero")
    return np.trunc(weights * equity / exposure).astype(int).rename("contracts")
