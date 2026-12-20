"""Candidate barrier rules. None of these calibrations is attributed to the manager."""
from math import sqrt
from statistics import NormalDist


def stop_distance(observation, config):
    # A driftless arithmetic Brownian barrier sampled continuously over H sessions.
    if config["stop_model"] == "probabilistic" and observation.sigma > 0:
        return float(
            observation.sigma * sqrt(config["barrier_sessions"])
            * NormalDist().inv_cdf(1 - config["hit_probability"] / 2)
        )
    return float(config["stop_atr"] * observation.atr)


def next_stop(direction, previous, extreme, distance):
    return direction * max(direction * previous, direction * extreme - distance)
