"""Generate the leader sanity-check plot and raw trace."""
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
import numpy as np

from models.leader import simulate_leader
from config import Config, excel_idm_sensitivity_config
from simulation import simulate
from metrics import summarize


def main() -> None:
    output = Path("results/baseline")
    output.mkdir(parents=True, exist_ok=True)
    trace = simulate_leader()
    pd.DataFrame(trace).to_csv(output / "leader_trace.csv", index=False)
    fig, axes = plt.subplots(3, 1, sharex=True, figsize=(8, 8), constrained_layout=True)
    for ax, key, label in zip(axes, ("position", "speed", "acceleration"),
                              ("Position (m)", "Speed (m/s)", "Acceleration (m/s²)")):
        ax.plot(trace["time"], trace[key], drawstyle="steps-post" if key == "acceleration" else "default", label="Leader")
        ax.set_ylabel(label)
        ax.grid(alpha=0.3)
        ax.legend()
    axes[0].set_title("Prescribed leader profile")
    axes[-1].set_xlabel("Time (s)")
    fig.savefig(output / "leader_profile.png", dpi=180)
    plt.close(fig)
    run_comparisons(output)


def run_comparisons(output: Path) -> None:
    from dataclasses import replace
    c = Config()
    results = {name: simulate(name, c) for name in ("idm", "acc")}
    common_limits = {}
    for kind in ("velocity", "spacing", "acceleration"):
        series = []
        for r in results.values():
            series.append(r.speed if kind == 'velocity' else r.acceleration if kind == 'acceleration' else r.position[:, :-1] - r.position[:, 1:] - c.vehicle_length)
        low, high = min(np.nanmin(a) for a in series), max(np.nanmax(a) for a in series)
        if kind == 'spacing': low = min(0, low)
        margin = max((high-low)*0.05, 0.1)
        common_limits[kind] = (low-margin, high+margin)
    summaries, followers = [], []
    for name, result in results.items():
        summary, rows = summarize(result, c)
        summaries.append(dict(scenario=name, **summary))
        followers.extend(dict(scenario=name, **row) for row in rows)
        for kind, values, unit in [("velocity", result.speed, "Speed (m/s)"),
                                   ("spacing", result.position[:, :-1]-result.position[:, 1:]-c.vehicle_length, "Gap (m)"),
                                   ("acceleration", result.acceleration, "Acceleration (m/s²)")]:
            fig, ax = plt.subplots(figsize=(8, 4.5), constrained_layout=True)
            for j in range(values.shape[1]):
                ax.plot(result.time, values[:, j], label=f"Vehicle {j+1 if kind == 'spacing' else j}")
            if kind == "spacing": ax.axhline(0, color="black", linestyle="--", linewidth=0.8)
            if result.collision_time is not None: ax.axvline(result.collision_time, color="red", label="First contact")
            ax.set(xlabel="Time (s)", ylabel=unit, title=f"{name.upper()} {kind}" + (" — collision" if result.collision_time is not None else ""))
            ax.set_ylim(*common_limits[kind])
            ax.grid(alpha=.3); ax.legend(); fig.savefig(output / f"{kind}_{name}.png", dpi=180); plt.close(fig)
    summary_df = pd.DataFrame(summaries)
    summary_df.to_csv(output / "metrics_summary.csv", index=False)
    pd.DataFrame(followers).to_csv(output / "metrics_followers.csv", index=False)
    # Write a Markdown table without requiring the optional tabulate dependency.
    columns = list(summary_df.columns)
    lines = ["| " + " | ".join(columns) + " |", "| " + " | ".join(["---"] * len(columns)) + " |"]
    for row in summary_df.itertuples(index=False, name=None):
        lines.append("| " + " | ".join("N/A" if pd.isna(v) else f"{v:.4g}" if isinstance(v, float) else str(v) for v in row) + " |")
    (output / "metrics_summary.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    fig, ax = plt.subplots(figsize=(7, 4), constrained_layout=True)
    for name in results:
        rows = [r for r in followers if r['scenario'] == name]
        ax.plot([0]+[r['vehicle'] for r in rows], [1]+[r['amplification'] for r in rows], marker='o', label=name.upper())
    ax.set(xlabel="Vehicle index", ylabel="Leader-normalized speed amplitude", title="Observed amplification (0–60 s or until contact)"); ax.grid(alpha=.3); ax.legend()
    fig.savefig(output / "amplification_comparison.png", dpi=180); plt.close(fig)
    sweep = []
    for h in (0.8, 1.2, 1.5, 2.0):
        cfg = replace(c, headway=h); s, _ = summarize(simulate('acc', cfg), cfg)
        sweep.append(dict(headway_s=h, **s))
    fig, axes = plt.subplots(1, 2, figsize=(9, 4), constrained_layout=True)
    for ax, key, label in zip(axes, ('min_gap_m', 'max_follower_amplification'), ('Minimum gap (m)', 'Maximum follower amplification')):
        ax.plot([r['headway_s'] for r in sweep], [r[key] for r in sweep], marker='o'); ax.set(xlabel='ACC headway (s)', ylabel=label); ax.grid(alpha=.3)
    fig.suptitle('ACC headway sweep (fixed initial gap)'); fig.savefig(output / 'headway_sweep.png', dpi=180); plt.close(fig)
    checks = []
    for name in ('idm', 'acc'):
        for dt in (0.1, 0.05):
            cfg = replace(c, dt=dt); s, _ = summarize(simulate(name, cfg), cfg)
            checks.append(dict(scenario=name, dt_s=dt, **s))
    cfg = excel_idm_sensitivity_config(); s, _ = summarize(simulate('idm', cfg), cfg)
    checks.append(dict(scenario='idm_excel_parameters', dt_s=cfg.dt, **s))
    pd.DataFrame(checks).to_csv(output / 'sensitivity.csv', index=False)
    gain_rows = []
    for ks in (0.1, 0.2, 0.3):
        for kv in (0.3, 0.5, 0.8):
            cfg = replace(c, acc_ks=ks, acc_kv=kv)
            s, _ = summarize(simulate('acc', cfg), cfg)
            gain_rows.append(dict(ks=ks, kv=kv, **s))
    gains = pd.DataFrame(gain_rows)
    fig, axes = plt.subplots(1, 2, figsize=(10, 4), constrained_layout=True)
    for ax, metric, title in zip(axes, ('min_gap_m', 'max_follower_amplification'), ('Minimum gap (m)', 'Maximum follower amplification')):
        matrix = gains.pivot(index='kv', columns='ks', values=metric)
        im = ax.imshow(matrix.to_numpy(), origin='lower', aspect='auto')
        ax.set(xticks=range(3), xticklabels=matrix.columns, yticks=range(3), yticklabels=matrix.index,
               xlabel='Spacing gain ks (s⁻²)', ylabel='Relative-speed gain kv (s⁻¹)', title=title)
        for row in range(3):
            for col in range(3): ax.text(col, row, f'{matrix.iloc[row, col]:.2f}', ha='center', va='center', color='white' if matrix.iloc[row, col] < (matrix.to_numpy().min()+matrix.to_numpy().max())/2 else 'black')
        fig.colorbar(im, ax=ax)
    fig.suptitle('ACC gain sweep, headway 1.5 s'); fig.savefig(output / 'acc_gain_sweep.png', dpi=180); plt.close(fig)
    braking_rows = []
    for braking in (2.0, 3.0):
        cfg = replace(c, leader_braking=braking)
        for name in ('idm', 'acc'):
            s, _ = summarize(simulate(name, cfg), cfg)
            braking_rows.append(dict(leader_braking_mps2=braking, scenario=name, **s))
    pd.DataFrame(braking_rows).to_csv(output / 'braking_sensitivity.csv', index=False)


if __name__ == "__main__":
    main()
