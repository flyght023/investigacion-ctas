"""Regularized and dynamic estimates of tradable market exposures."""
import numpy as np



def fit_regression(x, y, method, ridge, l1_ratio, half_life):
    size, dimensions = x.shape
    weights = np.ones(size) if half_life is None else 2 ** (
        (np.arange(size) - size + 1) / half_life
    )
    weights /= weights.sum()
    center_x = weights @ x
    center_y = weights @ y
    centered = x - center_x
    scale = np.sqrt(weights @ centered ** 2)
    if (scale <= 1e-12).any():
        raise ValueError("Factor sin variación en la ventana")
    design = centered / scale * np.sqrt(weights[:, None])
    response = (y - center_y) * np.sqrt(weights)
    gram = design.T @ design
    cross = design.T @ response
    if method == "ols":
        raw, _, rank, _ = np.linalg.lstsq(design, response, rcond=None)
        if rank < dimensions:
            raise ValueError("OLS no está identificado en esta ventana")
    elif method == "ridge":
        raw = np.linalg.solve(gram + ridge * np.eye(dimensions), cross)
    elif method == "elastic_net":
        raw = np.zeros(dimensions)
        shrinkage = ridge * l1_ratio
        for _ in range(5000):
            previous = raw.copy()
            for column in range(dimensions):
                partial = cross[column] - gram[column] @ raw + gram[column, column] * raw[column]
                raw[column] = (
                    np.sign(partial) * max(abs(partial) - shrinkage, 0)
                    / (gram[column, column] + ridge * (1 - l1_ratio))
                )
            if np.max(np.abs(raw - previous)) < 1e-10:
                break
        else:
            raise ValueError("Elastic Net no convergió")
    else:
        raise ValueError(f"Método no reconocido: {method}")
    beta = raw / scale
    return float(center_y - center_x @ beta), beta
