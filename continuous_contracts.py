"""Forward additive signal series. Cash P&L uses the linked raw dated contracts."""
from types import SimpleNamespace
import pandas as pd
from rollover import schedule


def markets(rows, roll_days):
    result = {}
    for market, table in rows.groupby("market", sort=True):
        offset, previous = 0.0, None
        bars = {}
        for raw, old in schedule(table, roll_days):
            if previous is not None and raw.multiplier != previous.multiplier:
                raise ValueError(f"{market}: se requiere una conversión explícita del multiplicador")
            if old is not None:
                if raw.date >= old.last_trade or (
                    pd.notna(old.first_notice) and raw.date >= old.first_notice
                ):
                    raise ValueError(f"{market}: roll en fecha de entrega o vencimiento")
                offset += old.open - raw.open
            bars[raw.date] = SimpleNamespace(
                raw=raw, old=old,
                open=raw.open + offset, high=raw.high + offset,
                low=raw.low + offset, settle=raw.settle + offset,
            )
            previous = raw
        if not bars:
            raise ValueError(f"{market}: ninguna sesión con contrato elegible")
        result[market] = bars
    return result


def continuous_frame(bars):
    fields = ["open", "high", "low", "settle"]
    return pd.DataFrame.from_dict(
        {date: {name: getattr(bar, name) for name in fields}
         for date, bar in bars.items()}, orient="index"
    ).sort_index()
