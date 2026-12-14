"""Offline, single-change drift model. Time units follow the input."""
from dataclasses import dataclass
from math import erfc, exp, isfinite, log, pi, sqrt


@dataclass(frozen=True)
class Fit:
    change_time: float | None
    drifts: tuple[float, ...]
    sigma: float
    bic_gain: float  # single minus best two-stage score


def _prefix(steps):
    """Weighted Welford update on slopes. Weight = elapsed time."""
    weight = mean = ss = 0.0
    yield mean, ss
    for dt, dx in steps:
        weight += dt
        gap = dx / dt - mean
        mean += gap * (dt / weight)
        ss += dt * gap * (dx / dt - mean)
        if not isfinite(ss) or not isfinite(mean):
            raise ValueError("rescale timestamps or indicator")
        yield mean, max(0.0, ss)


def fit(points, min_steps=8):
    """Compare one vs two drifts with common diffusion on the observed prefix."""
    n = len(points) - 1
    if not isinstance(min_steps, int) or min_steps < 2 or n < 2 * min_steps:
        raise ValueError("need min_steps >= 2 and at least 2*min_steps+1 observations")
    if any(not isfinite(t) or not isfinite(x) for t, x in points):
        raise ValueError("measurements must be finite")
    steps = [(u - t, y - x) for (t, x), (u, y) in zip(points, points[1:])]
    if any(dt <= 0 or not isfinite(dt) for dt, _ in steps):
        raise ValueError("timestamps must strictly increase with finite gaps")
    left = list(_prefix(steps))
    right = list(_prefix(reversed(steps)))[::-1]
    one, total = left[n]
    residual, k = min((left[j][1] + right[j][1], j)
                      for j in range(min_steps, n - min_steps + 1))
    if total <= 0 or residual <= 1e-24 * total or not isfinite(residual):
        raise ValueError("degenerate fit: check for noise-free or constant data")
    gain = n * (log(total) - log(residual)) - 2 * log(n)
    if gain > 0:
        return Fit(points[k][0], (left[k][0], right[k][0]), sqrt(residual/n), gain)
    return Fit(None, (one,), sqrt(total/n), gain)


def _erfcx(z):
    """Scaled complementary error function for nonnegative z."""
    if z < 24:
        return exp(z*z) * erfc(z)
    v = 0.5 / (z*z)
    return (1 - v + 3*v*v - 15*v**3 + 105*v**4) / (sqrt(pi)*z)


def cdf(time, gap, drift, sigma):
    """CDF of first passage at a positive gap under constant positive drift."""
    if not isfinite(time) or any(not isfinite(x) or x <= 0 for x in (gap, drift, sigma)):
        raise ValueError("require finite time and positive finite model parameters")
    if time <= 0:
        return 0.0
    scale = sigma * sqrt(time) * sqrt(2)
    a, b = (gap - drift*time)/scale, (gap + drift*time)/scale
    # b^2 - a^2 = 2 * gap * drift / sigma^2. Never exponentiate that ratio.
    return min(1.0, 0.5 * (erfc(a) + exp(-a*a) * _erfcx(b)))


def quantile(p, gap, drift, sigma):
    if not 0 < p < 1:
        raise ValueError("probability must be between 0 and 1")
    lo, hi = 0.0, gap / drift
    if hi <= 0 or not isfinite(hi):
        raise ValueError("rescale the indicator or time axis")
    while cdf(hi, gap, drift, sigma) < p:
        hi *= 2
    for _ in range(100):
        mid = lo + (hi-lo)/2
        if cdf(mid, gap, drift, sigma) < p:
            lo = mid
        else:
            hi = mid
        if hi-lo <= 1e-12*hi:
            return hi
    raise ValueError("quantile did not converge; rescale the data")


def predict(points, threshold, min_steps=8):
    """Assume the final fitted drift persists. Refuse prior observed crossings."""
    if not isfinite(threshold):
        raise ValueError("threshold must be finite")
    if any(x >= threshold for _, x in points):
        raise ValueError("threshold already reached in the supplied history")
    model = fit(points, min_steps)
    drift = model.drifts[-1]
    if drift <= 0:
        raise ValueError("nonpositive current drift: no finite unconditional mean RUL")
    gap = threshold - points[-1][1]
    return {
        "observations": len(points), "as_of": points[-1][0],
        "threshold": threshold, "current_hi": points[-1][1],
        "stages": len(model.drifts), "change_time": model.change_time,
        "drifts": model.drifts, "sigma": model.sigma, "bic_gain": model.bic_gain,
        "rul_mean": gap / drift,
        **{f"rul_p{p:02}": quantile(p/100, gap, drift, model.sigma)
           for p in (5, 50, 95)}
    }
