"""Generate detailed plots, ACC sensitivity studies, and GIFs per arrangement."""
import argparse
from dataclasses import replace
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from PIL import Image, ImageDraw, ImageFont

from config import Config
from metrics import summarize
from platoon import Platoon
from simulation import simulate


def plot_trace(platoon, result, c, output):
    gaps = result.position[:, :-1] - result.position[:, 1:] - c.vehicle_length
    for name, values, ylabel in [('velocity', result.speed, 'Speed (m/s)'),
                                 ('spacing', gaps, 'Bumper gap (m)'),
                                 ('acceleration', result.acceleration, 'Applied acceleration (m/s²)')]:
        fig, ax = plt.subplots(figsize=(8, 4.5), constrained_layout=True)
        for j in range(values.shape[1]):
            i = j + 1 if name == 'spacing' else j
            label = 'Leader' if i == 0 else f'{i}: {platoon.followers[i-1].upper()}'
            ax.plot(result.time, values[:, j], label=label)
        if name == 'spacing': ax.axhline(0, color='black', linestyle='--', linewidth=.8)
        if result.collision_time is not None:
            ax.axvline(result.collision_time, color='red', linestyle='--', label='First contact')
        ax.set(xlabel='Time (s)', ylabel=ylabel, title=f'{platoon.name.upper()} — {name}' + (' — CONTACT' if result.collision_time is not None else ''))
        ax.grid(alpha=.3); ax.legend(ncol=2); fig.savefig(output / f'{name}.png', dpi=150); plt.close(fig)


def sensitivity(platoon, c, output):
    if platoon.acc_count == 0:
        return
    heads, gains = [], []
    for h in (.8, 1.2, 1.5, 2.0):
        cfg = replace(c, acc_headway=h)
        summary, _ = summarize(simulate(platoon, cfg), cfg)
        heads.append({'acc_headway_s': h, **summary})
    for ks in (.1, .2, .3):
        for kv in (.3, .5, .8):
            cfg = replace(c, acc_ks=ks, acc_kv=kv)
            summary, _ = summarize(simulate(platoon, cfg), cfg)
            gains.append({'ks': ks, 'kv': kv, **summary})
    heads, gains = pd.DataFrame(heads), pd.DataFrame(gains)
    heads.to_csv(output / 'headway_sweep.csv', index=False)
    gains.to_csv(output / 'gain_sweep.csv', index=False)
    fig, axes = plt.subplots(1, 2, figsize=(9, 4), constrained_layout=True)
    for ax, metric, label in zip(axes, ('min_gap_m', 'max_follower_amplification'), ('Minimum gap (m)', 'Max follower amplification')):
        for _, row in heads.iterrows():
            ax.scatter(row['acc_headway_s'], row[metric], marker='x' if row['collision_count'] else 'o', color='red' if row['collision_count'] else 'steelblue')
        ax.set(xlabel='ACC headway (s)', ylabel=label); ax.grid(alpha=.3)
    fig.suptitle(f'{platoon.name.upper()} — ACC headway; × = contact'); fig.savefig(output / 'headway_sweep.png', dpi=150); plt.close(fig)
    fig, axes = plt.subplots(1, 2, figsize=(10, 4), constrained_layout=True)
    for ax, metric, label in zip(axes, ('min_gap_m', 'max_follower_amplification'), ('Minimum gap (m)', 'Max follower amplification')):
        matrix = gains.pivot(index='kv', columns='ks', values=metric)
        im = ax.imshow(matrix, origin='lower', aspect='auto')
        ax.set(xticks=range(3), xticklabels=matrix.columns, yticks=range(3), yticklabels=matrix.index, xlabel='ks (s⁻²)', ylabel='kv (s⁻¹)', title=label)
        for y, kv in enumerate(matrix.index):
            for x, ks in enumerate(matrix.columns):
                row = gains[(gains.ks == ks) & (gains.kv == kv)].iloc[0]
                ax.text(x, y, f'{row[metric]:.2f}' + ('*' if row.collision_count else ''), ha='center', va='center', color='white', bbox={'facecolor':'black','alpha':.5,'edgecolor':'none','pad':1})
        fig.colorbar(im, ax=ax)
    fig.suptitle(f'{platoon.name.upper()} — ACC gain sweep; * = contact'); fig.savefig(output / 'gain_sweep.png', dpi=150); plt.close(fig)


def animate(platoon, result, c, output):
    # 5 fps; 0.4 simulated seconds per frame = 2x real time.
    stride = max(1, round(.4 / c.dt))
    indices = list(range(0, len(result.time), stride))
    if indices[-1] != len(result.time)-1: indices.append(len(result.time)-1)
    relative = result.position - result.position[:, [0]]
    lower, upper = float(relative.min()) - c.vehicle_length - 10, 15
    def px(x): return 70 + (x-lower) * 800 / (upper-lower)
    try:
        font = ImageFont.truetype('/System/Library/Fonts/Helvetica.ttc', 18)
        small = ImageFont.truetype('/System/Library/Fonts/Helvetica.ttc', 14)
    except OSError:
        font = small = ImageFont.load_default()
    frames = []
    for k in indices:
        im = Image.new('RGB', (940, 270), '#f7f8fa'); d = ImageDraw.Draw(im)
        d.text((25, 15), f'Leader > {platoon.name.upper()}', fill='#172335', font=font)
        d.text((25, 45), f'Time: {result.time[k]:.1f} s  |  Playback: 2×', fill='#34465a', font=small)
        d.rectangle((70, 95, 870, 153), fill='#dce2e8', outline='#8795a4')
        d.line((70, 124, 870, 124), fill='white', width=2)
        for i in reversed(range(c.vehicles)):
            front = px(relative[k, i]); rear = px(relative[k, i]-c.vehicle_length)
            color = '#e27835' if i == 0 else '#4489c8' if platoon.followers[i-1] == 'idm' else '#30a674'
            d.rectangle((rear, 107, front, 141), fill=color, outline='#203040', width=2)
            d.text((rear, 159), f'{i}: {result.speed[k,i]:.1f}', fill='#172335', font=small)
        gaps = result.position[k, :-1] - result.position[k, 1:] - c.vehicle_length
        contact = result.collision_time is not None and k == len(result.time)-1
        d.text((25, 190), f'Min gap: {min(gaps):.1f} m' + (f'  |  CONTACT at {result.collision_time:.2f} s' if contact else ''), fill='#ba2626' if contact else '#34465a', font=small)
        d.text((25, 219), 'Orange: leader  Blue: IDM  Green: ACC   |   Index: speed (m/s)', fill='#34465a', font=small)
        d.text((25, 242), 'Leader-relative positions; vehicle lengths and gaps use the same scale.', fill='#34465a', font=small)
        frames.append(im.quantize(colors=128))
    frames[0].save(output / 'animation.gif', save_all=True, append_images=frames[1:], duration=200, loop=0, optimize=False)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--models', nargs='+', choices=('idm', 'acc'), help='follower models from front to rear; omit for all 16')
    parser.add_argument('--output', type=Path, default=Path('results/mixed/details'))
    args = parser.parse_args()
    if args.models and len(args.models) != 4: parser.error('provide exactly four follower models')
    cases = (Platoon(tuple(args.models)),) if args.models else Platoon.all_arrangements(4)
    c = Config()
    for platoon in cases:
        output = args.output / platoon.name; output.mkdir(parents=True, exist_ok=True)
        result = simulate(platoon, c)
        plot_trace(platoon, result, c, output)
        sensitivity(platoon, c, output)
        animate(platoon, result, c, output)
        print(f'Finished {platoon.name}', flush=True)


if __name__ == '__main__': main()
