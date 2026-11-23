"""ARIMA(1,1,0) with drift, constrained conditional least squares.

Time is the last axis; all other axes are independent series. The fixed order
is a declared modelling choice, not an automatic AIC search or an MLE fit.
"""
import numpy as np

LABEL = 'ARIMA(1,1,0) з дрейфом'


def forecast(values, steps):
    y = np.asarray(values, dtype=float)
    if y.ndim < 1 or y.shape[-1] < 4 or not np.isfinite(y).all():
        raise ValueError('ARIMA потребує щонайменше чотирьох скінченних послідовних значень')
    if not isinstance(steps, int) or steps < 1:
        raise ValueError('Горизонт ARIMA має бути додатним цілим числом')
    delta = np.diff(y, axis=-1)
    x, target = delta[..., :-1], delta[..., 1:]
    mx, my = x.mean(axis=-1), target.mean(axis=-1)
    centered = x-mx[..., None]
    denominator = np.sum(centered**2, axis=-1)
    phi = np.divide(np.sum(centered*(target-my[..., None]), axis=-1), denominator,
                    out=np.zeros_like(denominator), where=denominator > 1e-12)
    # Constrained CLS optimum: refit intercept after constraining the slope.
    phi = np.clip(phi, -.98, .98)
    intercept = my-phi*mx
    last_delta, level = delta[..., -1], y[..., -1].copy()
    output = []
    for _ in range(steps):
        last_delta = intercept+phi*last_delta
        level = level+last_delta
        output.append(level.copy())
    return np.stack(output, axis=-1)


def monthly_forecast(rows, metric, steps):
    """Remove training-only calendar means, forecast residual level, restore season."""
    values = np.asarray([r[metric] for r in rows], dtype=float)
    months = np.asarray([int(r['date'][5:])-1 for r in rows])
    normal = np.asarray([values[months == m].mean() for m in range(12)])
    future_months = (months[-1]+np.arange(1, steps+1)) % 12
    return forecast(values-normal[months], steps)+normal[future_months]


def cube_forecast(cube, origin, steps):
    """Calendar-month annual subseries, independent for each grid cell/metric."""
    history = np.moveaxis(cube[:, :origin+1], 1, -1)
    return np.moveaxis(forecast(history, steps), -1, 1)
