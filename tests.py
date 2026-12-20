"""Regression tests for time alignment, rolls, risk and reproducibility."""
import tempfile
import unittest
from pathlib import Path
import numpy as np
import pandas as pd
from continuous_contracts import markets
from data_loader import read_config, read_returns
from demo import generate
from futures_data import read_futures
from portfolio import target_contracts
from position_sizing import locked_and_open
from regression_models import fit_regression
from signals import features
from stop_management import next_stop
from top_down import replicate
from trend import simulate


class Models(unittest.TestCase):
    def test_linear_identification(self):
        x = np.random.default_rng(7).normal(size=(120, 3))
        y = 0.25 + x @ np.array([0.3, -0.8, 0.4])
        alpha, beta = fit_regression(x, y, "ols", 0.1, 0, None)
        self.assertAlmostEqual(alpha, 0.25)
        np.testing.assert_allclose(beta, [0.3, -0.8, 0.4], atol=1e-10)

    def test_signal_uses_prior_boundary(self):
        prices = pd.Series([10, 11, 12, 14, 12])
        f = features(pd.DataFrame({"settle": prices, "high": prices + 1, "low": prices - 1}), 3, 2, 2)
        self.assertEqual(f.direction.iloc[3], 1)
        self.assertEqual(f.upper.iloc[3], 12)
        self.assertEqual(next_stop(-1, 14, 10, 2), 12)
        self.assertEqual(locked_and_open(1, 2, 100, 120, 90, 10, 1), (400, 200, 400))

    def test_rounding(self):
        w = pd.Series({"X": 0.55, "Y": -0.55})
        q = pd.DataFrame({"market": ["X", "Y"], "settle": [100, 100],
                          "multiplier": [10, 10], "fx": [1, 1]})
        self.assertEqual(target_contracts(w, 2000, q).tolist(), [1, -1])

    def test_synthetic_end_to_end_and_future_changes(self):
        config = read_config("config.yaml")
        with tempfile.TemporaryDirectory() as temporary:
            path = Path(temporary)
            generate(path)
            x, y = [read_returns(path / name) for name in ("factors.csv", "target.csv")]
            settings = config["top_down"]
            output, weights = replicate(x, y, settings)
            first = x.index.get_loc(weights.index[0])
            self.assertAlmostEqual(output.excess.iloc[0], 0)
            self.assertAlmostEqual(output.excess.iloc[1], 0)
            self.assertAlmostEqual(output.excess.iloc[2], weights.iloc[0] @ x.iloc[first + 2])
            cutoff = x.index[600]
            later = y.copy()
            later.loc[later.index > cutoff, "total"] += 0.05
            pd.testing.assert_frame_equal(weights.loc[:cutoff], replicate(x, later, settings)[1].loc[:cutoff])
            for method in ("ols", "elastic_net", "kalman", "ensemble"):
                self.assertFalse(replicate(x, y, {**settings, "method": method})[1].empty)
            tape = markets(read_futures(path / "contracts.csv"), config["trend"]["roll_days"])
            cash = read_returns(path / "cash.csv")["cash"]
            result, trades, fills, positions = simulate(tape, cash, config["capital_eur"], config["trend"])
            self.assertTrue(np.isfinite(result.replica).all())
            self.assertFalse(trades.empty)
            self.assertTrue((fills.reason == "roll_open").any())
            self.assertTrue((fills.reason == "scale_in").any())
            for name in tape:
                roll = next(bar for bar in tape[name].values() if bar.old is not None)
                previous_date = max(date for date in tape[name] if date < roll.raw.date)
                previous = tape[name][previous_date]
                self.assertAlmostEqual(roll.open - previous.settle, roll.old.open - previous.raw.settle)
            self.assertEqual(positions.groupby("date").size().iloc[-1], len(tape))


if __name__ == "__main__":
    unittest.main()
