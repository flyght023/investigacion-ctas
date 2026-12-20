"""Random-walk state, filtered estimates and Joseph covariance update."""
import numpy as np


class DynamicBeta:
    def __init__(self, factors, process_variance, observation_variance):
        if process_variance <= 0 or observation_variance <= 0:
            raise ValueError("Las varianzas del filtro deben ser positivas")
        self.state = np.zeros(factors + 1)
        self.covariance = np.diag([1e-4] + [1.0] * factors)
        self.process = np.diag([process_variance / 10000] + [process_variance] * factors)
        self.observation = observation_variance
        self.identity = np.eye(factors + 1)

    def update(self, x, y):
        covariance = self.covariance + self.process
        if not (np.isfinite(x).all() and np.isfinite(y)):
            self.covariance = covariance
            return
        observation = np.r_[1.0, x]
        gain = covariance @ observation / (
            observation @ covariance @ observation + self.observation
        )
        self.state += gain * (y - observation @ self.state)
        projection = self.identity - np.outer(gain, observation)
        self.covariance = (
            projection @ covariance @ projection.T
            + self.observation * np.outer(gain, gain)
        )
