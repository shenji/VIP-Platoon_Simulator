"""Metrics from simulated trajectories; collisions terminate the observation."""
import numpy as np
from config import Config
from simulation import Result


def summarize(result: Result, c: Config) -> tuple[dict, list[dict]]:
    gaps = result.position[:, :-1] - result.position[:, 1:] - c.vehicle_length
    closing = result.speed[:, 1:] - result.speed[:, :-1]
    ttc = np.full_like(gaps, np.inf)
    np.divide(gaps, closing, out=ttc, where=(gaps > 0) & (closing > 0))
    amplitudes = np.ptp(result.speed, axis=0)
    ratios = amplitudes / amplitudes[0] if amplitudes[0] > 0 else np.full_like(amplitudes, np.nan)
    duration = result.time[-1] - result.time[0]
    def mean_time(values):
        if duration <= 0:
            return float('nan')
        widths = np.diff(result.time)
        if values.ndim > 1:
            widths = widths[:, None]
        return float(np.sum((values[:-1] + values[1:]) * 0.5 * widths, axis=0).mean() / duration)
    finite = ttc[np.isfinite(ttc) & (ttc > 0)]
    summary = dict(duration_s=duration, collision_count=len(result.collision_pairs), first_contact_s=result.collision_time,
                   min_gap_m=float(gaps.min()), min_ttc_s=float(finite.min()) if finite.size else None,
                   mean_follower_speed_mps=mean_time(result.speed[:, 1:]), mean_gap_m=mean_time(gaps),
                   max_follower_amplification=float(np.nanmax(ratios[1:])) if amplitudes[0] > 0 else None,
                   saturated_commands=int(np.sum(np.abs(result.raw_acceleration[:-1, 1:] - result.acceleration[:-1, 1:]) > 1e-10)))
    rows = []
    for i in range(1, c.vehicles):
        ft = ttc[:, i-1]; ft = ft[np.isfinite(ft) & (ft > 0)]
        rows.append(dict(vehicle=i, min_gap_m=float(gaps[:, i-1].min()), min_ttc_s=float(ft.min()) if ft.size else None,
                         mean_speed_mps=mean_time(result.speed[:, i]), mean_gap_m=mean_time(gaps[:, i-1]),
                         speed_amplitude_mps=float(amplitudes[i]), amplification=float(ratios[i])))
    return summary, rows
