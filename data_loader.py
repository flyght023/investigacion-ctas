"""CSV interfaces. A row is dated by its economic observation, not its release."""
from pathlib import Path
from urllib.request import urlopen
import json
import shutil
import numpy as np
import pandas as pd


def read_config(path):
    # JSON is a subset of YAML 1.2. Keep the executable configuration dependency-free.
    with open(path, encoding="utf-8") as file:
        return json.load(file)


def download_csv(url, path):
    """Retrieve a publicly accessible or licensed direct CSV URL supplied by the user."""
    if not url.startswith("https://"):
        raise ValueError("Se requiere una URL HTTPS")
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".part")
    try:
        with urlopen(url, timeout=30) as source, temporary.open("wb") as target:
            shutil.copyfileobj(source, target)
        pd.read_csv(temporary, nrows=1)
        temporary.replace(path)
    finally:
        temporary.unlink(missing_ok=True)


def dated_csv(path):
    table = pd.read_csv(path, parse_dates=["date"]).set_index("date").sort_index()
    if table.index.hasnans or table.index.has_duplicates:
        raise ValueError(f"{path}: fechas vacías o duplicadas")
    return table


def read_returns(path):
    table = dated_csv(path).apply(pd.to_numeric)
    if table.empty or np.isinf(table.to_numpy()).any():
        raise ValueError(f"{path}: se esperan rendimientos finitos o celdas vacías")
    return table


def target_excess(returns):
    """Convert total to excess geometrically. Market rows are already excess."""
    if "total" not in returns or "cash" not in returns:
        raise ValueError("El objetivo necesita columnas total y cash")
    if (returns[["total", "cash"]] <= -1).any().any():
        raise ValueError("Rendimiento total o de efectivo inferior o igual a -100%")
    return (1 + returns.total) / (1 + returns.cash) - 1
