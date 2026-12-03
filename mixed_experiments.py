"""Run every mixed-follower arrangement or a user-selected subset."""
import argparse
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from config import Config
from metrics import summarize
from platoon import Platoon
from simulation import simulate


def run(arrangements: tuple[Platoon, ...], config: Config, output: Path) -> None:
    output.mkdir(parents=True, exist_ok=True)
    summaries, follower_rows = [], []
    for platoon in arrangements:
        result = simulate(platoon, config)
        summary, rows = summarize(result, config)
        metadata = dict(arrangement=platoon.name, idm_count=platoon.idm_count, acc_count=platoon.acc_count)
        summaries.append({**metadata, **summary, 'contact_followers': ','.join(map(str, result.collision_pairs))})
        follower_rows.extend({**metadata, 'model': platoon.followers[row['vehicle']-1], **row} for row in rows)
        trace = {'time_s': result.time}
        for i in range(config.vehicles):
            trace[f'x_{i}_m'] = result.position[:, i]
            trace[f'v_{i}_mps'] = result.speed[:, i]
            trace[f'a_raw_{i}_mps2'] = result.raw_acceleration[:, i]
            trace[f'a_{i}_mps2'] = result.acceleration[:, i]
            if i:
                trace[f'gap_{i}_m'] = result.position[:, i-1] - result.position[:, i] - config.vehicle_length
        case_dir = output / 'details' / platoon.name
        case_dir.mkdir(parents=True, exist_ok=True)
        pd.DataFrame(trace).to_csv(case_dir / 'trace.csv', index=False)
    summary_df = pd.DataFrame(summaries)
    summary_df.to_csv(output / 'summary.csv', index=False)
    pd.DataFrame(follower_rows).to_csv(output / 'followers.csv', index=False)

    fig, axes = plt.subplots(1, 2, figsize=(12, max(4, len(arrangements) * .38)), sharey=True, constrained_layout=True)
    y = np.arange(len(summary_df))
    labels = summary_df['arrangement'].str.upper()
    for ax, metric, label in zip(axes, ('min_gap_m', 'max_follower_amplification'), ('Minimum gap (m)', 'Max follower speed amplification')):
        for index, row in summary_df.iterrows():
            # Collision-terminated runs are outlined and explicitly labelled.
            ax.scatter(row[metric], index, marker='x' if row['collision_count'] else 'o',
                       color='#c53b30' if row['collision_count'] else '#286aa1')
            if row['collision_count']:
                ax.annotate(f" contact at {row['first_contact_s']:.2f} s", (row[metric], index), fontsize=8)
        ax.set_yticks(y, labels=labels, fontsize=8)
        ax.set_xlabel(label); ax.grid(axis='x', alpha=.25)
    axes[0].invert_yaxis()
    fig.suptitle('Follower arrangements (front to rear); × = collision-terminated')
    fig.savefig(output / 'comparison.png', dpi=180); plt.close(fig)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group()
    group.add_argument('--models', nargs='+', choices=('idm', 'acc'), help='follower models from front to rear')
    group.add_argument('--acc-count', type=int, help='run all placements of this many ACC followers')
    parser.add_argument('--vehicles', type=int, default=5, help='total number of vehicles including leader (default: 5)')
    parser.add_argument('--output', type=Path, default=Path('results/mixed'), help='output directory')
    args = parser.parse_args()
    if args.vehicles < 2:
        parser.error('--vehicles must be at least 2')
    count = args.vehicles - 1
    if args.models:
        if len(args.models) != count:
            parser.error('--models must list exactly vehicles - 1 followers')
        arrangements = (Platoon(tuple(args.models)),)
    elif args.acc_count is not None:
        if not 0 <= args.acc_count <= count:
            parser.error('--acc-count must be between 0 and vehicles - 1')
        arrangements = Platoon.with_counts(count - args.acc_count, args.acc_count)
    else:
        arrangements = Platoon.all_arrangements(count)
    run(arrangements, Config(vehicles=args.vehicles), args.output)
    print(f'Completed {len(arrangements)} arrangements; outputs: {args.output}')


if __name__ == '__main__':
    main()
