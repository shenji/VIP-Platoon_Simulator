"""Adaptive cruise control acceleration command."""
from config import Config


def acceleration(gap: float, speed: float, predecessor_speed: float, c: Config) -> float:
    if gap <= 0:
        raise ValueError("collision: gap must be positive")
    headway = c.headway if c.acc_headway is None else c.acc_headway
    return c.acc_ks * (gap - c.s0 - headway * speed) + c.acc_kv * (predecessor_speed - speed)
