"""Portfolio event backtest with next-session fills and actual contract P&L."""
from math import ceil
import numpy as np
import pandas as pd
from continuous_contracts import continuous_frame
from execution import Lot, Order, Position, fee, mark_to_market
from position_sizing import locked_and_open, units_for_stop
from risk_management import allowed_units
from signals import features
from stop_management import next_stop, stop_distance


def at_close(position, bar, signal, equity, config):
    """Update the stop after testing the previously known level at this close."""
    if not np.isfinite(signal.atr) or signal.atr <= 0 or equity <= 0:
        return None
    mark, raw = bar.settle, bar.raw
    distance = max(raw.tick, stop_distance(signal, config))
    direction = position.direction
    if not position.size:
        direction = int(signal.direction)
        if not direction:
            return None
        quantity = units_for_stop(equity, config["initial_risk"], distance, raw.multiplier, raw.fx)
        return Order("add", direction, quantity, mark - direction * distance, "breakout")
    opposite = signal.direction == -direction
    exit_channel = signal.long_exit if direction > 0 else signal.short_exit
    if direction * (mark - position.stop) <= 0:
        quantity = position.size
        if config["partial_exits"] and len(position.lots) > 1:
            quantity = position.lots[-1].quantity
            # Re-anchor only after this partial exit decision, for the remaining campaign.
            stop = mark - direction * distance
        else:
            stop = position.stop
        return Order("reduce", direction, quantity, stop, "stop_close")
    if opposite or direction * (mark - exit_channel) < 0:
        return Order("reduce", direction, position.size, position.stop, "opposite_or_exit")
    position.extreme = direction * max(direction * position.extreme, direction * mark)
    position.stop = next_stop(direction, position.stop, position.extreme, distance)
    position.stop = direction * min(direction * position.stop, direction * mark - raw.tick)
    if (
        position.tranches >= config["max_tranches"]
        or direction * (mark - position.last_add) < config["add_atr"] * signal.atr
    ):
        return None
    marked, _, _ = locked_and_open(direction, position.size, position.average, mark,
                                    position.stop, raw.multiplier, raw.fx)
    to_stop = direction * (mark - position.stop) * raw.multiplier * raw.fx
    old_stop_pnl = direction * (position.stop - position.average) * position.size * raw.multiplier * raw.fx
    credit = config["profit_credit"] * max(0.0, marked)
    budget = min(equity * config["trade_risk_cap"] + min(0, old_stop_pnl),
                 equity * config["initial_risk"] + credit)
    quantity = max(0, int(budget / to_stop))
    return Order("add", direction, quantity, position.stop, "scale_in")


def simulate(tapes, cash, capital, config):
    if capital <= 0 or not 0 < config["hit_probability"] < 1:
        raise ValueError("Capital o probabilidad inválidos")
    if not 0 <= config["profit_credit"] <= 1 or config["max_tranches"] < 1:
        raise ValueError("Fracción de beneficios o número de tramos inválidos")
    dates = pd.DatetimeIndex(sorted(set().union(*(set(bars) for bars in tapes.values()))))
    if dates.empty:
        raise ValueError("No hay sesiones en el tape")
    cash = cash.reindex(dates)
    if cash.isna().any() or (cash <= -1).any():
        raise ValueError("Falta rendimiento de colateral en fechas operativas")
    frames = {name: continuous_frame(bars) for name, bars in tapes.items()}
    risk_factors = {}
    for name, bars in tapes.items():
        frame = frames[name]
        dated = pd.Series({date: abs(bar.raw.settle) for date, bar in bars.items()})
        risk_factors[name] = frame.settle.diff() / dated.shift().replace(0, np.nan)
    risk_frame = pd.DataFrame(risk_factors).replace([np.inf, -np.inf], np.nan)
    signals = {
        name: features(frame, config["entry"], config["exit"], config["atr_window"])
        for name, frame in frames.items()
    }
    positions = {name: Position() for name in sorted(tapes)}
    pending, daily, trades, events, orders = {}, [], [], [], []
    equity = capital
    for date in dates:
        today = {name: tapes[name][date] for name in positions if date in tapes[name]}
        risk_returns = None
        beginning = equity
        day_pnl = 0.0
        costs = 0.0
        for name, bar in today.items():
            raw, position = bar.raw, positions[name]
            previous = position.mark
            if position.size:
                open_quote = bar.old if bar.old is not None else raw
                if open_quote.contract != previous[0].contract:
                    raise ValueError(f"{name}: posición y contrato de apertura no concilian")
                gap = mark_to_market(position, previous[0].settle, open_quote.open,
                                     open_quote.multiplier, open_quote.fx)
                roll_fee = 0.0
                if bar.old is not None:
                    roll_fee = fee(bar.old, position.size, config) + fee(raw, position.size, config)
                    events.extend([
                        (date, name, bar.old.contract, -position.direction * position.size,
                         bar.old.open, "roll_close"),
                        (date, name, raw.contract, position.direction * position.size,
                         raw.open, "roll_open"),
                    ])
                day_pnl += gap - roll_fee
                costs += roll_fee
                position.trade_pnl += gap - roll_fee
        # Free margin through reductions before competing additions.
        ordered = sorted(today, key=lambda name: (name not in pending or pending[name].action != "reduce", name))
        open_equity = beginning + day_pnl
        for name in ordered:
            position, bar = positions[name], today[name]
            raw = bar.raw
            order = pending.pop(name, None)
            if order is None:
                continue
            if order.action == "reduce":
                size = min(position.size, order.quantity)
                remaining = size
                while remaining:
                    lot = position.lots[-1]
                    taken = min(lot.quantity, remaining)
                    lot.quantity -= taken
                    remaining -= taken
                    if not lot.quantity:
                        position.lots.pop()
                position.stop = order.stop
                if position.size:
                    position.extreme = bar.open
                signed = -order.direction * size
            else:
                distance = order.direction * (bar.open - order.stop)
                if distance <= 0:
                    continue
                raw_notional = abs(raw.open) * raw.multiplier * raw.fx
                if raw_notional <= 0:
                    continue
                allowance = config["initial_risk"] * open_equity
                if position.size:
                    marked = position.direction * (bar.open - position.average)
                    prior_locked = marked - distance
                    allowance = min(
                        config["trade_risk_cap"] * open_equity
                        + min(0, prior_locked * position.size * raw.multiplier * raw.fx),
                        allowance + config["profit_credit"]
                        * max(0, marked * position.size * raw.multiplier * raw.fx),
                    )
                maximum = units_for_stop(open_equity, max(0.0, allowance / open_equity),
                                         distance, raw.multiplier, raw.fx) if open_equity > 0 else 0
                order.quantity = min(order.quantity, maximum)
                if risk_returns is None:
                    risk_returns = risk_frame.loc[:date].iloc[:-1].tail(config["risk_window"]).dropna()
                size = allowed_units(order, bar, positions, today, open_equity, config, risk_returns)
                if not size:
                    continue
                if not position.size:
                    position.direction = order.direction
                    position.extreme = bar.open
                    position.original_date = date
                    position.original_risk = size * distance * raw.multiplier * raw.fx
                position.stop = order.stop
                position.lots.append(Lot(size, bar.open, date))
                position.last_add = bar.open
                position.tranches += 1
                signed = order.direction * size
            charge = fee(raw, size, config)
            open_equity -= charge
            costs += charge
            day_pnl -= charge
            position.trade_pnl -= charge
            events.append((date, name, raw.contract, signed, raw.open, order.reason))
            if not position.size:
                position.mae = min(position.mae, position.trade_pnl)
                position.mfe = max(position.mfe, position.trade_pnl)
                trades.append((name, position.original_date, date, position.direction,
                               position.trade_pnl, position.mae, position.mfe, position.tranches))
                positions[name] = Position()
        for name, bar in today.items():
            position, raw = positions[name], bar.raw
            if position.size:
                delta = mark_to_market(position, raw.open, raw.settle, raw.multiplier, raw.fx)
                day_pnl += delta
                position.trade_pnl += delta
                position.mae = min(position.mae, position.trade_pnl)
                position.mfe = max(position.mfe, position.trade_pnl)
            position.mark = (raw, bar.settle)
        equity += beginning * cash.loc[date] + day_pnl
        if equity <= 0:
            raise RuntimeError(f"Patrimonio agotado en {date.date()}; no se generan órdenes posteriores")
        margin = 0.0
        for name, position in positions.items():
            if position.size:
                margin += position.size * position.mark[0].margin
            if name in today:
                order = at_close(position, today[name], signals[name].loc[date], equity, config)
                if order is not None and order.quantity:
                    pending[name] = order
            order = pending.get(name)
            if name in today:
                signed = position.direction * position.size
                move = (order.direction * order.quantity * (1 if order.action == "add" else -1)
                        if order else 0)
                risk = (locked_and_open(
                    position.direction, position.size, position.average, position.mark[1],
                    position.stop, position.mark[0].multiplier, position.mark[0].fx
                ) if position.size else (0.0, 0.0, 0.0))
                orders.append((date, name, position.mark[0].contract, signed, signed + move,
                               position.stop if position.size else np.nan, *risk,
                               order.reason if order else "hold"))
        daily.append((date, equity / beginning - 1, equity, costs, margin / equity))
    return (
        pd.DataFrame(daily, columns=["date", "replica", "equity", "cost_eur", "margin_ratio"])
        .set_index("date").assign(cash=cash),
        pd.DataFrame(trades, columns=["market", "entry", "exit", "direction", "pnl_eur",
                                     "mae_close_eur", "mfe_close_eur", "tranches"]),
        pd.DataFrame(events, columns=["date", "market", "contract", "quantity", "open", "reason"]),
        pd.DataFrame(orders, columns=["date", "market", "contract", "contracts", "raw_target",
                                      "stop_signal_units", "open_mark_eur", "initial_capital_at_stop_eur",
                                      "open_profit_at_risk_eur", "reason"]),
    )
