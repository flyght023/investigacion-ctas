"""Simple gross, margin, concentration and covariance guards for new orders."""
import numpy as np
from portfolio import portfolio_vol
from position_sizing import loss_to_stop


def exposure_values(direction, quantity, bar, stop):
    raw = bar.raw
    return np.array([
        quantity * abs(raw.open) * raw.multiplier * raw.fx,
        quantity * raw.margin,
        loss_to_stop(direction, quantity, bar.open, stop, raw.multiplier, raw.fx),
    ])


def allowed_units(order, bar, positions, today, equity, config, risk_returns=None):
    if equity <= 0:
        return 0
    used, sector = np.zeros(3), 0.0
    for name, position in positions.items():
        if position.size:
            quote = today.get(name)
            if quote is not None:
                values = exposure_values(position.direction, position.size, quote, position.stop)
                source = quote.raw
            else:
                source, mark = position.mark
                values = np.array([
                    position.size * abs(source.settle) * source.multiplier * source.fx,
                    position.size * source.margin,
                    loss_to_stop(position.direction, position.size, mark, position.stop,
                                 source.multiplier, source.fx),
                ])
            used += values
            if source.sector == bar.raw.sector:
                sector += values[2]
    single = exposure_values(order.direction, 1, bar, order.stop)
    limits = equity * np.array(
        [config["gross_cap"], config["margin_cap"], config["portfolio_stop_cap"]]
    )
    remaining_sector = equity * config["sector_stop_cap"] - sector
    fractions = np.divide(limits - used, single, out=np.full(3, np.inf), where=single > 0)
    if single[2] > 0:
        fractions[2] = min(fractions[2], remaining_sector / single[2])
    if (limits < used).any() or remaining_sector < 0:
        return 0
    size = max(0, int(np.floor(min(order.quantity, *fractions))))
    if risk_returns is None or len(risk_returns) < 20:
        return size
    weights = []
    for name in risk_returns.columns:
        position = positions[name]
        if not position.size:
            weights.append(0.0)
            continue
        quote = today.get(name)
        raw, price = (quote.raw, quote.raw.open) if quote else (position.mark[0], position.mark[0].settle)
        weights.append(position.direction * position.size * abs(price) * raw.multiplier * raw.fx / equity)
    if bar.raw.market not in risk_returns.columns:
        return size
    index = risk_returns.columns.get_loc(bar.raw.market)
    weights = np.array(weights)
    values = risk_returns.to_numpy()
    initial_risk = portfolio_vol(weights, values)
    cap = max(config["portfolio_vol_cap"], initial_risk)
    while size > 0:
        proposed = weights.copy()
        proposed[index] += order.direction * single[0] * size / equity
        if portfolio_vol(proposed, values) <= cap + 1e-12:
            break
        size -= 1
    return size
