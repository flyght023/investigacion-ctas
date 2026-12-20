"""Simulated executions only. Orders are quantities signed at the next session open."""
from dataclasses import dataclass, field


@dataclass
class Lot:
    quantity: int
    entry: float
    date: object


@dataclass
class Position:
    direction: int = 0
    lots: list = field(default_factory=list)
    stop: float = 0.0
    extreme: float = 0.0
    last_add: float = 0.0
    tranches: int = 0
    mark: object = None
    trade_pnl: float = 0.0
    mae: float = 0.0
    mfe: float = 0.0
    original_date: object = None
    original_risk: float = 0.0

    @property
    def size(self):
        return sum(lot.quantity for lot in self.lots)

    @property
    def average(self):
        return sum(lot.entry * lot.quantity for lot in self.lots) / self.size


@dataclass
class Order:
    action: str
    direction: int
    quantity: int
    stop: float
    reason: str


def fee(raw, quantity, config):
    return abs(quantity) * (
        config["fee_eur"] + config["slippage_ticks"] * raw.tick * raw.multiplier * raw.fx
    )


def mark_to_market(position, old_price, new_price, multiplier, fx):
    return position.direction * position.size * (new_price - old_price) * multiplier * fx
