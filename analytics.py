"""Daily and monthly series must be analyzed at their respective frequency."""
import numpy as np
import pandas as pd



def drawdown(returns):
    equity = (1 + returns).cumprod()
    return equity / equity.cummax().clip(lower=1.0) - 1


def report(result, periods=252):
    r = result.replica.dropna()
    if r.empty:
        raise ValueError("Sin rendimientos para analizar")
    a = (r - result.cash.reindex(r.index)).dropna() if "cash" in result else r
    vol = r.std()
    dd = drawdown(r)
    cagr = (1 + r).prod() ** (periods / len(r)) - 1
    downside = np.sqrt(np.mean(np.minimum(a, 0) ** 2))
    var = r.quantile(0.05)
    duration = int((dd < 0).groupby((dd >= 0).cumsum()).sum().max())
    metrics = {
        "observations": len(r), "cagr": cagr, "vol": vol * np.sqrt(periods),
        "sharpe_excess": a.mean() / a.std() * np.sqrt(periods) if a.std() > 0 else np.nan,
        "max_drawdown": dd.min(), "drawdown_duration_periods": duration,
        "sortino_excess": a.mean() / downside * np.sqrt(periods) if downside > 0 else np.nan,
        "calmar": cagr / abs(dd.min()) if dd.min() < 0 else np.nan,
        "skew": r.skew(), "excess_kurtosis": r.kurt(), "ulcer_index": np.sqrt(np.mean(dd ** 2)),
        "var_95_loss": -var, "expected_shortfall_95_loss": -r[r <= var].mean(),
    }
    if "benchmark" in result:
        pair = result[["replica", "benchmark"]].dropna()
        if len(pair) >= 3 and pair.benchmark.std() > 0:
            err = pair.replica - pair.benchmark
            slope = pair.benchmark.cov(pair.replica) / pair.benchmark.var()
            tail = pair[pair.benchmark <= pair.benchmark.quantile(0.05)]
            down = pair[pair.benchmark < 0]
            metrics.update(
                n_common=len(pair), pearson=pair.replica.corr(pair.benchmark),
                spearman=pair.replica.rank().corr(pair.benchmark.rank()),
                r_squared=pair.replica.corr(pair.benchmark) ** 2, adjusted_r_squared=1 - (1 - pair.replica.corr(pair.benchmark) ** 2)
                * (len(pair) - 1) / (len(pair) - 2),
                tracking_error=err.std() * np.sqrt(periods),
                information_ratio=err.mean() / err.std() * np.sqrt(periods) if err.std() > 0 else np.nan,
                mae=err.abs().mean(), rmse=np.sqrt(np.mean(err ** 2)), beta=slope,
                alpha_per_period=pair.replica.mean() - slope * pair.benchmark.mean(),
                directional_accuracy=(np.sign(pair.replica) == np.sign(pair.benchmark)).mean(),
                downside_correlation=down.replica.corr(down.benchmark) if len(down) >= 3 else np.nan,
                joint_lower_tail=(
                    tail.replica <= pair.replica.quantile(0.05)
                ).mean() if len(tail) else np.nan,
            )
    return pd.Series(metrics)


def block_bootstrap(pair, count=1000, block=20, seed=17, periods=252):
    """Paired circular block bootstrap. Input must have a consecutive calendar."""
    pair = pair[["replica", "benchmark"]].dropna().to_numpy()
    length = len(pair)
    if not 1 <= block <= length or count < 1:
        raise ValueError("Bloque o número de réplicas inválidos")
    rng = np.random.default_rng(seed)
    values = []
    for _ in range(count):
        starts = rng.integers(length, size=int(np.ceil(length / block)))
        selection = (starts[:, None] + np.arange(block)) % length
        sample = pair[selection.ravel()[:length]]
        correlation = np.corrcoef(sample.T)[0, 1] if sample.std(axis=0).min() > 0 else np.nan
        values.append([correlation, np.diff(sample, axis=1).std(ddof=1) * np.sqrt(periods)])
    return pd.DataFrame(values, columns=["pearson", "tracking_error"]).quantile([0.025, 0.5, 0.975])
