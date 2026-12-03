"""Synchronous platoon integration, terminating at first contact."""
from dataclasses import dataclass
import numpy as np
from config import Config
from models import acc, idm, leader
from platoon import Platoon


@dataclass
class Result:
    time: np.ndarray
    position: np.ndarray
    speed: np.ndarray
    raw_acceleration: np.ndarray
    acceleration: np.ndarray
    collision_time: float | None
    collision_pairs: tuple[int, ...]


def simulate(model: str | Platoon, c: Config = Config(), order=None) -> Result:
    if isinstance(model, str):
        if model not in ("idm", "acc"):
            raise ValueError("model must be idm or acc")
        platoon = Platoon((model,) * (c.vehicles - 1))
    elif isinstance(model, Platoon):
        platoon = model
    else:
        raise TypeError("model must be a model name or Platoon")
    if c.vehicles < 2 or c.initial_gap <= 0 or c.initial_speed < 0:
        raise ValueError("invalid initial conditions")
    if len(platoon.followers) != c.vehicles - 1:
        raise ValueError("number of follower models must equal vehicles - 1")
    # Reuse leader validation for grid alignment and duration.
    times = leader.simulate_leader(c)["time"]
    n = c.vehicles
    order = list(range(1, n)) if order is None else list(order)
    if sorted(order) != list(range(1, n)):
        raise ValueError("order must contain each follower exactly once")
    xs = [-np.arange(n, dtype=float) * (c.vehicle_length + c.initial_gap)]
    vs = [np.full(n, c.initial_speed)]
    raws, applied = [], []
    collision_time, pairs = None, ()
    policies = {'idm': idm.acceleration, 'acc': acc.acceleration}
    for k, t in enumerate(times[:-1]):
        x, v = xs[-1], vs[-1]
        raw = np.zeros(n)
        raw[0] = leader.acceleration(round(float(t), 10), c)
        for i in order:
            gap = x[i-1] - x[i] - c.vehicle_length
            raw[i] = policies[platoon.followers[i-1]](gap, v[i], v[i-1], c)
        a = np.clip(raw, -c.max_braking, c.max_acceleration)
        # The prescribed leader input is independent of follower controller limits.
        a[0] = raw[0]
        def state_at(elapsed):
            values = [leader.integrate(x[i], v[i], a[i], elapsed) for i in range(n)]
            return np.array([p[0] for p in values]), np.array([p[1] for p in values])
        # Within each interval, relative position is piecewise quadratic with
        # breakpoints at vehicle stopping times. Find the earliest zero exactly.
        contacts = []
        for i in range(1, n):
            stops = [(-v[j] / a[j]) for j in (i-1, i) if a[j] < 0 and 0 < -v[j] / a[j] < c.dt]
            cuts = sorted(set([0.0, *stops, c.dt]))
            for left, right in zip(cuts[:-1], cuts[1:]):
                xl, vl = (x, v) if left == 0 else state_at(left)
                g = xl[i-1] - xl[i] - c.vehicle_length
                relative_v = vl[i-1] - vl[i]
                relative_a = (a[i-1] if vl[i-1] > 1e-12 or a[i-1] > 0 else 0) - (a[i] if vl[i] > 1e-12 or a[i] > 0 else 0)
                roots = np.roots([0.5 * relative_a, relative_v, g]) if abs(relative_a) > 1e-12 else ([-g / relative_v] if abs(relative_v) > 1e-12 else [])
                valid = [float(np.real(r)) for r in roots if abs(np.imag(r)) < 1e-9 and -1e-10 <= np.real(r) <= right-left+1e-10]
                if valid:
                    contacts.append((left + max(0.0, min(valid)), i))
                    break
        elapsed = min((item[0] for item in contacts), default=c.dt)
        if contacts:
            collision_time = float(t + elapsed)
            pairs = tuple(i for event, i in contacts if abs(event - elapsed) < 1e-9)
        nx, nv = state_at(elapsed)
        raws.append(raw); applied.append(a)
        xs.append(nx); vs.append(nv)
        if contacts:
            break
    end_times = times[:len(xs)].copy()
    if collision_time is not None:
        end_times[-1] = collision_time
    # Commands describe intervals; last state has no following command.
    raws.append(np.full(n, np.nan)); applied.append(np.full(n, np.nan))
    return Result(end_times, np.array(xs), np.array(vs), np.array(raws), np.array(applied), collision_time, pairs)
