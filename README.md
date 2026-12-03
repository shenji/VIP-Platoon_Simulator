# Platoon control simulator

The simulation core includes the prescribed leader, synchronous vehicle updates, IDM and ACC, and generates comparison metrics and plots.

Requires Python 3.11 or newer.

```sh
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m pytest -q
python experiments.py
python mixed_experiments.py
python mixed_details.py
python animate.py
```

`python experiments.py` generates the leader trace, baseline comparison plots and summaries, and braking/time-step sensitivity results in `results/baseline/`. Run `mixed_experiments.py` for the per-scenario traces and `mixed_details.py` for the full-ACC sweep CSVs referenced by the report. Acceleration at each sample is the command for the following interval; the final sample has no following command. The time step must align with the duration and all leader phase boundaries. The integrator stops a vehicle at zero speed within a step instead of allowing backward motion.

`python animate.py` generates `results/baseline/platoon_comparison.gif`, a side-by-side baseline animation at twice real time. Positions are shown relative to each scenario's leader and retain the same horizontal scale for vehicle lengths and gaps. Labels give vehicle index and speed. If a scenario terminates on collision, the animation ends at the shorter available trace; use the numerical outputs for exact contact time and metrics.

## Mixed IDM and ACC platoons

```sh
python mixed_experiments.py
python mixed_experiments.py --acc-count 2 --output results/mixed_two_acc
python mixed_experiments.py --models idm acc acc idm --output results/mixed_custom
```

The first command runs all 2⁴=16 configurations for four followers. The second runs every placement of two ACC followers and two IDM followers. The third runs the explicitly ordered arrangement; model names always run from the follower immediately behind the leader to the last vehicle. `--vehicles` changes the total vehicle count including the leader. Number of cases doubles with each added follower. All cases use the same leader and initial physical conditions. The commands produce `summary.csv`, `followers.csv`, and `comparison.png` in their output directory, plus a `details/<arrangement>/trace.csv` for each arrangement. A collision ends its run at first contact; its shorter-window metrics must not be treated as directly comparable to full runs. The comparison plot marks these runs with a cross.

For Python use, `Platoon(('idm', 'acc', 'acc', 'idm'))` specifies the ordering, `Platoon.with_counts(2, 2)` enumerates the six possible orderings, and `Platoon.all_arrangements(4)` enumerates all 16. Pass a `Platoon` and a matching `Config(vehicles=5)` to `simulate`. The previous `simulate('idm')` and `simulate('acc')` interfaces remain available.

`python mixed_details.py` generates a subdirectory per arrangement under `results/mixed/details/`: speed, gap and acceleration figures, an animation GIF, and ACC headway and gain sweep figures and CSVs. To run one case use `python mixed_details.py --models idm acc acc idm`. The all-IDM arrangement has no ACC sensitivity output. Headway sensitivity changes ACC vehicles only; IDM parameters and the initial 32 m gap stay fixed. Gain sensitivity varies ACC ks and kv for all ACC followers simultaneously. The plots flag collision-terminated runs, whose observation windows differ and should not be compared as if complete. GIFs show leader-relative positions at twice real time; blue is IDM and green is ACC.

Results are organized into `baseline/` for the original side-by-side comparison and unique sanity checks, and `mixed/` for the 16-arrangement summary and per-arrangement details. The all-IDM and all-ACC traces and sweep CSVs are stored only under their corresponding `mixed/details/` directories; baseline plots are kept because they use matched axes for direct comparison. These results are generated files and are ignored by Git.

Metrics use the full 0–60 s window, or the interval up to first contact when a collision occurs. Mean values are time-weighted trapezoidal averages. A collision-terminated run is shorter and its averages and amplification are not directly comparable to a complete run. Collision count is the number of pairs making contact at the first event, after which the run stops. TTC is calculated only for positive gaps and closing speeds; no finite TTC is reported as N/A. Amplification is peak-to-peak speed range divided by the leader's range over the same observed window. This describes the simulated event, not a proof of string stability. Headway sweeps hold the initial physical gap fixed. The initial 32 m gap matches the ACC target at 20 m/s but is not the exact IDM equilibrium, so early transients affect comparisons.

The gain sweep tests ks={0.1, 0.2, 0.3} s⁻² and kv={0.3, 0.5, 0.8} s⁻¹ with all other baseline settings fixed. The stronger-braking case applies -3 m/s² from 10–14 s, holds 8 m/s until 24 s, and returns to 20 m/s at +2 m/s² by 30 s. It changes the magnitude of the speed disturbance as well as braking, so it is a stress scenario rather than an isolated braking-rate comparison. No gain has been selected as optimal.

## Relationship to the supplied workbook

The primary experiment retains the specification's five vehicles, matched initial conditions, leader profile, physical limits, and IDM/ACC defaults. `data/vip note.xlsx` Sheet1 is a three-vehicle example with samples at 0–1 s. Its IDM formula (H3/I3) informs the model; the separate `excel_idm_sensitivity_config()` supplies its IDM values: s0=2 m, T=1.2 s, desired speed=25 m/s, a=1.8 m/s² and b=2.5 m/s². It keeps the five-vehicle setup and prescribed leader, so it is a sensitivity case, not a reproduction of the spreadsheet. Its headway also changes the ACC target if the same config is used for ACC; use it only for the IDM sensitivity case.

The workbook's CAV formula L3 includes a free-speed term and a fixed 25 m position-difference target, unlike the specification's time-headway ACC. Its coefficients therefore are not directly interchangeable with ACC gains. The workbook uses position differences without subtracting vehicle length, and forward Euler position updates; this simulator uses bumper gaps and constant-acceleration kinematics as specified. The workbook's IDM desired-spacing expression also lacks the specification's `max(0, ...)`. These differences preclude treating the spreadsheet's trajectories as a direct validation target. The workbook itself is not modified.
