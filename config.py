"""Configurable parameters for the platoon experiment (SI units)."""
from dataclasses import dataclass


@dataclass(frozen=True)
class Config:
    vehicles: int = 5
    duration: float = 60.0
    dt: float = 0.1
    initial_speed: float = 20.0
    initial_gap: float = 32.0
    vehicle_length: float = 5.0
    max_acceleration: float = 2.0
    max_braking: float = 6.0
    leader_braking: float = 2.0
    s0: float = 2.0
    headway: float = 1.5
    acc_headway: float | None = None  # None uses headway; allows ACC-only sweeps.
    idm_desired_speed: float = 30.0
    idm_acceleration: float = 2.0
    idm_comfortable_braking: float = 2.0
    idm_exponent: float = 4.0
    acc_ks: float = 0.2
    acc_kv: float = 0.5


def excel_idm_sensitivity_config() -> Config:
    """Five-car sensitivity case using IDM parameters from Sheet1 H3/I3.

    The leader, physical setup, and acceleration limits remain those of the
    specification. This is not a reproduction of the spreadsheet scenario.
    """
    return Config(headway=1.2, idm_desired_speed=25.0,
                  idm_acceleration=1.8, idm_comfortable_braking=2.5)
