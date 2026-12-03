"""Prescribed leader motion and constant-acceleration kinematics."""
import numpy as np

from config import Config


def acceleration(t: float, config: Config = Config()) -> float:
    if 10 <= t < 14:
        return -config.leader_braking
    if 24 <= t < 24 + 2 * config.leader_braking:
        return 2.0
    return 0.0


def integrate(x: float, v: float, a: float, dt: float) -> tuple[float, float]:
    """Integrate until stopping, then hold position for the rest of the step."""
    if v < 0 or dt <= 0:
        raise ValueError("speed must be nonnegative and dt positive")
    moving_time = min(dt, -v / a) if a < 0 else dt
    return x + v * moving_time + 0.5 * a * moving_time**2, max(0.0, v + a * dt)


def simulate_leader(config: Config = Config()) -> dict[str, np.ndarray]:
    # Require all phase changes on the grid: otherwise a step straddles a change.
    if config.dt <= 0 or config.duration <= 0:
        raise ValueError("duration and dt must be positive")
    if not 0 < config.leader_braking <= min(6.0, config.initial_speed / 4):
        raise ValueError("leader braking must be positive, within physical limits, and not stop the leader")
    boundaries = (config.duration, *(b for b in (10, 14, 24, 24 + 2 * config.leader_braking) if b < config.duration))
    if any(not np.isclose(b / config.dt, round(b / config.dt), rtol=0, atol=1e-9) for b in boundaries):
        raise ValueError("duration and leader phase boundaries must align with dt")
    t = np.arange(round(config.duration / config.dt) + 1) * config.dt
    x, v = np.zeros_like(t), np.full_like(t, config.initial_speed)
    a = np.array([acceleration(round(float(time), 10), config) for time in t])
    for k in range(len(t) - 1):
        x[k + 1], v[k + 1] = integrate(x[k], v[k], a[k], config.dt)
    return {"time": t, "position": x, "speed": v, "acceleration": a}
