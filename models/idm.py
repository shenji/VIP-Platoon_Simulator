"""Intelligent Driver Model acceleration command."""
import math
from config import Config


def acceleration(gap: float, speed: float, predecessor_speed: float, c: Config) -> float:
    if gap <= 0:
        raise ValueError("collision: gap must be positive")
    desired = c.s0 + max(0.0, speed * c.headway + speed * (speed - predecessor_speed) / (2 * math.sqrt(c.idm_acceleration * c.idm_comfortable_braking)))
    return c.idm_acceleration * (1 - (speed / c.idm_desired_speed) ** c.idm_exponent - (desired / max(gap, 1e-3)) ** 2)
