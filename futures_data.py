"""Normalize physical futures rows before selecting a daily roll schedule."""
import numpy as np
import pandas as pd

NUMERIC = ["open", "high", "low", "settle", "volume", "multiplier", "tick", "fx", "margin"]
REQUIRED = ["date", "market", "sector", "contract", "first_notice", "last_trade", *NUMERIC]


def read_futures(path):
    frame = pd.read_csv(path, dtype={key: str for key in ["market", "sector", "contract"]})
    absent = set(REQUIRED) - set(frame)
    if absent:
        raise ValueError(f"Faltan columnas de futuros: {sorted(absent)}")
    for field in ("date", "first_notice", "last_trade"):
        frame[field] = pd.to_datetime(frame[field], errors="raise")
    frame[NUMERIC] = frame[NUMERIC].apply(pd.to_numeric)
    if frame.empty or frame.duplicated(["date", "market", "contract"]).any():
        raise ValueError("Datos vacíos o duplicados por fecha, mercado y contrato")
    if frame[["date", "last_trade", "market", "contract", "sector"]].isna().any().any():
        raise ValueError("Faltan fechas o identificadores obligatorios")
    if not np.isfinite(frame[NUMERIC].to_numpy()).all():
        raise ValueError("Cotizaciones o especificaciones no finitas")
    if (frame[["multiplier", "tick", "fx", "margin"]] <= 0).any().any():
        raise ValueError("Multiplicador, tick, FX y margen deben ser positivos")
    if (
        (frame.volume < 0).any()
        or (frame.high < frame[["open", "settle", "low"]].max(axis=1)).any()
        or (frame.low > frame[["open", "settle", "high"]].min(axis=1)).any()
        or (frame.date > frame.last_trade).any()
    ):
        raise ValueError("OHLC, volumen o vencimiento inválido")
    return frame.sort_values(["date", "market", "last_trade", "contract"])
