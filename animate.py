"""Render the two baseline simulations as a leader-relative animated GIF."""
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

from config import Config
from simulation import simulate


def main() -> None:
    config = Config()
    runs = {name: simulate(name, config) for name in ("idm", "acc")}
    fps, stride = 10, 2  # 0.2 simulated seconds per frame: 2x playback.
    sample_count = min(len(r.time) for r in runs.values())
    indices = list(range(0, sample_count, stride))
    if indices[-1] != sample_count - 1:
        indices.append(sample_count - 1)
    relative = [r.position - r.position[:, [0]] for r in runs.values()]
    lower = min(float(np.min(r)) for r in relative) - config.vehicle_length - 10
    upper = 15.0
    left, right = 90, 940
    scale = (right - left) / (upper - lower)
    def px(distance):
        return left + (distance - lower) * scale

    try:
        font = ImageFont.truetype('/System/Library/Fonts/Helvetica.ttc', 18)
        small = ImageFont.truetype('/System/Library/Fonts/Helvetica.ttc', 14)
    except OSError:
        font = small = ImageFont.load_default()
    frames = []
    colors = ['#e27835', '#4489c8', '#4489c8', '#4489c8', '#4489c8']
    for k in indices:
        image = Image.new('RGB', (1024, 430), '#f7f8fa')
        draw = ImageDraw.Draw(image)
        draw.text((30, 15), 'Platoon response: IDM vs ACC', fill='#172335', font=font)
        draw.text((30, 42), f'Simulation time: {runs["idm"].time[k]:.1f} s   |   Playback: 2× real time', fill='#34465a', font=small)
        for lane, (name, r) in enumerate(runs.items()):
            y = 105 + lane * 145
            draw.text((30, y - 23), name.upper(), fill='#172335', font=font)
            draw.rectangle((left, y, right, y + 58), fill='#dce2e8', outline='#8795a4')
            draw.line((left, y + 29, right, y + 29), fill='#ffffff', width=2)
            for i in reversed(range(config.vehicles)):
                front = px(r.position[k, i] - r.position[k, 0])
                rear = px(r.position[k, i] - r.position[k, 0] - config.vehicle_length)
                draw.rectangle((rear, y + 12, front, y + 46), fill=colors[i], outline='#203040', width=2)
                draw.text((rear, y + 62), f'{i}: {r.speed[k, i]:.1f}', fill='#172335', font=small, anchor='lt')
            gaps = r.position[k, :-1] - r.position[k, 1:] - config.vehicle_length
            draw.text((left, y + 84), f'Minimum current gap: {min(gaps):.1f} m' + ('  |  CONTACT' if r.collision_time is not None and k == len(r.time)-1 else ''), fill='#34465a', font=small)
        draw.text((30, 401), 'Orange: leader   Blue: followers   Numbers: vehicle index and speed (m/s)', fill='#34465a', font=small)
        draw.text((30, 379), 'Horizontal positions are relative to the leader; vehicle length and gaps share the same scale.', fill='#34465a', font=small)
        frames.append(image.quantize(colors=128))
    output = Path('results/baseline')
    output.mkdir(parents=True, exist_ok=True)
    frames[0].save(output / 'platoon_comparison.gif', save_all=True, append_images=frames[1:], duration=1000 // fps, loop=0, optimize=False)


if __name__ == '__main__':
    main()
