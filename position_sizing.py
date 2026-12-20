"""Risk in EUR at the decision price. Negative settlement prices are supported."""
from math import floor


def units_for_stop(equity, fraction, distance, multiplier, fx):
    unit_risk = distance * multiplier * fx
    return max(0, floor(equity * fraction / unit_risk)) if unit_risk > 0 else 0


def loss_to_stop(direction, quantity, mark, stop, multiplier, fx):
    return quantity * max(direction * (mark - stop), 0.0) * multiplier * fx


def locked_and_open(direction, quantity, average, mark, stop, multiplier, fx):
    value_per_point = quantity * multiplier * fx
    open_profit = direction * (mark - average) * value_per_point
    stop_profit = direction * (stop - average) * value_per_point
    return open_profit, max(0.0, -stop_profit), max(0.0, open_profit - max(0, stop_profit))
