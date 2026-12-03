# Longitudinal Platoon Control: IDM, ACC, and Mixed-Vehicle Simulations

## Abstract

This study examines how a braking and acceleration maneuver propagates through a five-vehicle, single-lane platoon. The leader follows a prescribed speed profile, while four followers use either the Intelligent Driver Model (IDM), a simplified adaptive cruise control (ACC) law, or a mixture of the two. Under matched baseline initial conditions, both the all-IDM and all-ACC platoons completed the 60 s simulation without detected contact. The minimum bumper gaps were 20.40 m and 19.02 m, respectively. The leader-normalized peak-to-peak speed variation decreased from 1.002 to 0.931 between the first and fourth IDM followers, whereas it increased from 1.037 to 1.094 for ACC. All 16 combinations of follower types were evaluated; with two ACC vehicles, minimum gap varied from 19.14 to 19.91 m across the six possible placements. An idealized continuous-time ACC analysis provides a possible explanation for the observed propagation, but neither this analysis nor a single simulated event proves real-world safety or establishes string stability for all conditions.

## 1. Objective and scope

The objective is to compare safety-related indicators, traffic efficiency proxies, and observed propagation of a leader's speed disturbance under IDM and ACC. The primary comparison uses the same leader motion and the same initial physical state for both all-IDM and all-ACC cases. An additional mixed-platoon study considers how ACC share and placement affect the results.

The simulation is deterministic and longitudinal: there is one lane, no lane changes, intersections, merges, or outside traffic. IDM is a car-following behavior model used here as a simplified human-driven baseline; ACC is a feedback controller. They are alternative acceleration laws, not stacked layers. The implementation is an idealized model, not a validated representation of any specific driver or commercial ACC system.

## 2. Platoon setup and leader

There are five vehicles indexed 0–4, with vehicle 0 the leader and vehicles 1–4 ordered from front to rear. Position denotes the front bumper and increases in the direction of travel. Each vehicle has length 5 m. The initial leader position is 0 m, follower front positions are −37, −74, −111, and −148 m, and all speeds are 20 m/s. Thus each adjacent bumper gap is initially 32 m. The simulation lasts 60 s, with an inclusive initial sample and time step Δt = 0.1 s.

For follower i, the actual bumper gap and closing speed are

\[
s_i=x_{i-1}-x_i-L_{i-1}, \qquad \Delta v_i=v_i-v_{i-1}.
\]

Positive Δv indicates approach to the predecessor. The leader's prescribed acceleration is:

| Time (s) | Acceleration (m/s²) | Resulting speed |
|---|---:|---|
| 0–10 | 0 | 20 m/s |
| 10–14 | −2 | Decreases from 20 to 12 m/s |
| 14–24 | 0 | 12 m/s |
| 24–28 | +2 | Increases from 12 to 20 m/s |
| 28–60 | 0 | 20 m/s |

![Leader position, speed, and acceleration](../results/baseline/leader_profile.png)

**Figure 1.** Prescribed leader profile. The braking and acceleration phases are the disturbance applied to the platoon.

## 3. Follower models

### 3.1 IDM: human-driven baseline

For positive gap, follower acceleration is

\[
a_{\mathrm{IDM},i}=a\left[1-\left(\frac{v_i}{v_0}\right)^\delta-\left(\frac{s_i^*}{s_i}\right)^2\right],
\qquad
s_i^*=s_0+\max\!\left(0,v_iT+\frac{v_i\Delta v_i}{2\sqrt{ab}}\right).
\]

Here s₀ = 2 m is the standstill gap, T = 1.5 s the desired time headway, v₀ = 30 m/s the desired free speed, a = 2 m/s² the IDM acceleration parameter, b = 2 m/s² the comfortable-braking parameter, and δ = 4. The model's desired gap changes with speed and relative speed. An approaching follower has positive Δv, increasing the desired gap and, all else equal, requesting stronger braking. Parameter b is not the hard braking limit.

### 3.2 ACC: spacing and relative-speed feedback

The ACC target gap and raw acceleration command are

\[
s_{\mathrm{des},i}=s_0+h v_i, \qquad
a_{\mathrm{ACC},i}=k_s(s_i-s_{\mathrm{des},i})+k_v(v_{i-1}-v_i).
\]

The baseline parameters are s₀ = 2 m, h = 1.5 s, kₛ = 0.2 s⁻², and kᵥ = 0.5 s⁻¹. These are experimental settings, not a claim of optimality. Both IDM and ACC react to relative speed; they differ in how spacing, speed, and relative speed enter the acceleration law. The ACC has no predecessor-acceleration feedforward or communication delay.

## 4. Numerical method and evaluation

Every follower command in a step uses the same frozen state at its start. The raw follower acceleration is clipped to [−6, +2] m/s². Positive gaps below 0.001 m use 0.001 m as the IDM denominator to avoid numerical division by zero; nonpositive gaps are treated as contact. With acceleration held constant over a step, motion is updated by

\[
x_{k+1}=x_k+v_k\Delta t+\tfrac12 a_k\Delta t^2, \qquad
v_{k+1}=\max(0,v_k+a_k\Delta t).
\]

If a vehicle reaches zero speed during a step, it travels only until stopping and stays stationary for the remainder. Contact is detected using the piecewise kinematics within a time step. A run terminates at the first contact rather than continuing with overlapping vehicles. Metrics from a terminated run cover only the observed interval and must not be compared as equivalent to full-duration results.

The main measures are:

- **Safety indicators:** minimum bumper gap and minimum finite positive time to collision (TTC), where TTC = sᵢ/(vᵢ − vᵢ₋₁) for a positive gap and positive closing speed. Nonclosing cases have infinite TTC and are excluded from the finite minimum. TTC assumes the instantaneous relative speed persists; it is not a forecast of actual collision.
- **Efficiency proxies:** mean follower speed and mean follower gap, time-averaged across the 60 s interval and averaged over followers. They are not estimates of roadway capacity.
- **Observed disturbance propagation:** over the common 0–60 s window, Aᵢ = max(vᵢ) − min(vᵢ) and Gᵢ = Aᵢ/A₀. For this leader profile A₀ = 8 m/s. These peak-to-peak ratios include any initial transient and do not constitute an all-frequency proof of string stability.

## 5. Results

### 5.1 Baseline comparison

Both homogeneous scenarios ran for 60 s without detected contact. ACC differences below are relative to IDM; percentage differences use IDM as the reference.

| Metric | IDM | ACC | ACC − IDM |
|---|---:|---:|---:|
| Minimum bumper gap (m) | 20.40 | 19.02 | −1.38 (−6.8%) |
| Minimum finite TTC (s) | 8.72 | 7.35 | −1.36 (−15.6%) |
| Mean follower speed (m/s) | 17.98 | 18.13 | +0.16 (+0.9%) |
| Mean follower gap (m) | 31.49 | 29.20 | −2.29 (−7.3%) |

![Baseline safety, efficiency and amplification comparisons](../analysis/baseline_comparison.png)

**Figure 2.** Baseline indicators computed from the saved simulation traces. The two models show different trade-offs in this setting; positive minimum gap and TTC do not establish safety in general. Full values and percentage changes: [baseline comparison CSV](../analysis/baseline_comparison.csv). Velocity, spacing, and applied acceleration traces are available for [IDM](../results/mixed/details/idm-idm-idm-idm/) and [ACC](../results/mixed/details/acc-acc-acc-acc/).

### 5.2 Observed speed-disturbance propagation

| Follower | IDM amplitude (m/s) | IDM Gᵢ | ACC amplitude (m/s) | ACC Gᵢ |
|---|---:|---:|---:|---:|
| 1 | 8.014 | 1.002 | 8.298 | 1.037 |
| 2 | 7.878 | 0.985 | 8.496 | 1.062 |
| 3 | 7.674 | 0.959 | 8.649 | 1.081 |
| 4 | 7.450 | 0.931 | 8.756 | 1.094 |

![Leader-normalized follower speed amplification](../analysis/follower_amplification.png)

**Figure 3.** Peak-to-peak speed amplitude normalized by the leader's 8 m/s amplitude; 1 is the leader reference. IDM's follower amplitude decreases from follower 1 to follower 4, while the baseline ACC amplitude increases. IDM follower 1 is slightly above 1, so it is not accurate to say every IDM follower attenuates relative to the leader. [Numerical data](../analysis/follower_amplification.csv).

### 5.3 Mixed platoons

All 16 front-to-rear IDM/ACC follower arrangements were simulated under the baseline leader and initial conditions. ACC penetration is the number of ACC followers divided by four; the leader is excluded. All arrangements completed the run without detected contact. At 50% penetration, the six placements produced minimum gaps of 19.14–19.91 m and maximum follower amplification ratios of 1.002–1.062. Thus placement as well as count is associated with the results in this finite experiment. The ranges represent different deterministic placements, not statistical confidence intervals.

![ACC penetration and variation across placements](../analysis/mixed_penetration.png)

**Figure 4.** Individual arrangements and the mean/range within each penetration level. [All arrangements](../analysis/mixed_arrangements.csv) and [penetration summaries](../analysis/mixed_penetration_summary.csv). The mean across placements is descriptive, not an estimate for a random real-world fleet.

### 5.4 Sensitivity to ACC settings and leader braking

With all four followers using ACC, the headway sweep held the initial 32 m gap fixed. At h = 0.8 s, minimum gap was 6.31 m, maximum follower amplification was 2.409, and 77 follower commands were clipped. At h = 2.0 s, the corresponding minimum gap was 26.06 m and maximum amplification was 0.997. Changing h also changes the initial spacing error, so this is not an equilibrium-controlled comparison. The tested nine-combination gain sweep likewise found smaller observed amplification for higher kᵥ in the tested range; no global optimum is established. [Headway data](../results/mixed/details/acc-acc-acc-acc/headway_sweep.csv); [gain data](../results/mixed/details/acc-acc-acc-acc/gain_sweep.csv).

For the stronger disturbance, the leader brakes at −3 m/s² from 10 to 14 s, holds 8 m/s until 24 s, and returns to 20 m/s at +2 m/s² by 30 s. Both homogeneous scenarios completed 60 s without detected contact. Relative to the baseline, minimum gap fell by 6.32 m (31.0%) for IDM and 6.49 m (34.1%) for ACC. The change includes a larger speed drop and longer recovery, not just a change in braking rate. [Braking data](../analysis/braking_comparison.csv).

![Braking sensitivity](../analysis/braking_comparison.png)

**Figure 5.** Effects of the two prescribed disturbances. These are scenario comparisons, not a controlled isolation of deceleration magnitude.

## 6. Discussion: why might propagation differ?

The baseline traces show different propagation, but they do not isolate a single cause. IDM adjusts a nonlinear acceleration law using actual gap, desired free speed, and a dynamic gap affected by relative speed. ACC uses a linear combination of spacing error and relative speed. Their distinct forms and selected parameters could contribute to the observed difference; it would be inappropriate to conclude that IDM is inherently stable or that ACC is inherently unstable.

### 6.1 An idealized ACC calculation

Consider identical followers with continuous-time point-mass dynamics, instantaneous sensing and actuation, no acceleration clipping or delay, and perturbations about a uniform equilibrium. The transfer function from predecessor velocity perturbation to follower velocity perturbation is

\[
H(p)=\frac{k_s+k_vp}{p^2+(k_v+k_sh)p+k_s}.
\]

For kₛ > 0 and a stable denominator, requiring |H(jω)| ≤ 1 for every frequency gives

\[
k_s h^2+2k_vh\ge 2.
\]

This follows from the denominator magnitude squared minus the numerator magnitude squared: ω²[ω² + kₛ(kₛh² + 2kᵥh − 2)]. For the baseline gains, the left side is 0.2(1.5)² + 2(0.5)(1.5) = 1.95 < 2. In this *idealized linear model*, some frequencies therefore have gain above one. That result is consistent with the observed ACC amplification, but it does not identify the cause of the finite-event ratio 1.094. The simulated system has discrete updates, limits, a finite disturbance and transient behavior; the calculation does not model all of them. Transfer-function string-stability analyses depend on the assumed dynamics and definition.

For illustration, h = 1.6 s gives 0.2(1.6)² + 2(0.5)(1.6) = 2.112, satisfying this idealized condition. **The 1.6 s case was not simulated here**; the inequality alone does not guarantee that its finite-run peak-to-peak ratio would be at most one.

### 6.2 Initial conditions and limitations

At 20 m/s the ACC target gap is 2 + 1.5 × 20 = 32 m, matching the initial gap. The same 32 m gap is not the IDM equilibrium at 20 m/s because its free-speed term is nonzero. IDM can therefore adjust before the leader brakes, and the 0–60 s speed range includes this initial transient. The comparison matches physical starting states rather than each model's equilibrium; both choices answer different questions.

Other limitations include one leader disturbance in the baseline, only four followers, identical model parameters within each type, no explicit sensing/communication/reaction delay, no actuator dynamics beyond clipping, no stochastic variation, and no empirical validation. A finite positive gap is not proof of safety, and a single finite-event amplitude ratio is not an all-frequency string-stability result. The stronger-braking case also changes multiple input features simultaneously.

## 7. Verification and future work

Automated tests cover the gap and model conventions, leader timing and analytical positions, kinematics including stopping, controller signs, frozen-snapshot ordering, acceleration limits, a between-step collision, and hand-constructed metric examples. Tests most recently passed 18 cases. A time-step sensitivity run at 0.05 s changed baseline minimum gaps from 20.397 to 20.390 m for IDM and from 19.016 to 19.005 m for ACC. This is a numerical sanity check rather than a formal convergence proof. [Time-step results](../results/baseline/sensitivity.csv).

Useful follow-ups are (1) test h = 1.6 s and other gain/headway combinations with the same documented conditions, (2) compare each law from its own equilibrium as a separate sensitivity study while retaining the matched-state baseline, (3) examine more leader disturbances and a longer observation window, and (4) add and validate realistic sensing, delay, and actuation assumptions. These proposed tests have not been performed unless already described in Section 5.

## 8. Conclusion

Under the chosen baseline conditions, both homogeneous platoons completed the run without detected contact. The all-ACC case had a smaller minimum gap and minimum finite TTC and a slightly higher mean follower speed than all-IDM. Peak-to-peak speed variation grew from the first to fourth ACC follower and declined over the same positions for IDM. Mixed-case results also varied with ACC placement. The idealized ACC frequency-domain condition is consistent with the observed baseline amplification, but parameter choices, model structure, and unequal initial equilibrium status limit causal interpretation. These results characterize the specified simulation rather than establish universal controller ranking or real-world safety.

## 9. Contributions and AI assistance

This is an individual project. The project owner selected the experimental direction and requested the simulator, analyses, and report. Codex assisted with implementation, verification, analysis, and report drafting. This statement is not the complete conversation record. The project owner should save and provide the actual ChatGPT and Codex conversation exports if required by the instructor.

