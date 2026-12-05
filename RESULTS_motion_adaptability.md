# Motion & adaptability study: spring-switched linkage finger

Scope: kinematic model of the two 4-bar configurations, switching conditions, fingertip trajectories, object-size adaptability, link-length sweeps, candidate comparison. Force / gripping-force analysis is the other half.

## 1. Model (assumptions are mine, replace with your measured geometry)
Planar, one finger (the other is the mirror image about x = 0). Units mm / deg.

- **Links:** crank O2-A (a), coupler A-B (b, spring-loaded), rocker/proximal finger O4-B-D (B at distance c, D at Lp), link 6 E-G (h), distal link D-T (Ld, pivot offset g), E is a point on the coupler.
- **Config 1 (before contact):** the spring link is rigid, so crank, coupler and finger form one 4-bar (O2-A-B-O4). Link 6 carries the distal link along, so the whole finger is a 1-DOF six-bar.
- **Switching:** the object stops the proximal link (B and D freeze). The coupler spring yields (length changes), and the loop B-E-G-D, with the stopped proximal link as ground, becomes the second 4-bar (Config 2). It drives the distal link, which wraps in.
- **Switching condition:** switch when the pad's normal force F_c on the proximal link satisfies F_c * s >= F_pre * c * sin(mu), where s = contact arm from O4 and mu = transmission angle at B. Switch-force ratio rho = c*sin(mu)/s.
- **Object:** circle of diameter 15-100 mm, centre 25-105 mm above the palm, closed on symmetrically by both fingers.
- **Grasp outcome per object:** 0 too large | 1 no contact | 2 distal/tip touches first (pinch, no switch) | 3 switched but distal never touches | 4 switched and wrapped. An **enclosing wrap** means the proximal and distal contacts straddle the object's equator (frictionless 2-D form-closure test).
- **Checks run:** all link lengths hold to 1e-13 mm over the stroke, and Config 2 matches Config 1 exactly at the switch point.

## 2. Candidate designs (data/candidates_params.csv)
B0 baseline = best random-search design that still assembles at +/-10% on every link. C1-C4 = hill-climb optimizations for different goals (max wrap area, widest size range, reliable switching, large objects).

| | B0 | C1 max wrap | C2 wide size | C3 reliable | C4 large obj |
|---|---|---|---|---|---|
| Enclosing wrap area (% of test grid) | 6 | **19** | 14 | 19 | 6 |
| Sizes wrappable (% of 15-100 mm) | 39 | 39 | **61** | 39 | 11 |
| Smallest wrapped size (mm) | 70 | 70 | **50** | 70 | 95 |
| Depth tolerance (mm of height) | 14 | 41 | 18 | 40 | **43** |
| Median switch-force ratio rho | 0.59 | 0.91 | 0.43 | 0.90 | 0.69 |
| Min transmission angle mu (deg) | 97 | 80 | 60 | 82 | 105 |
| Spring stroke needed (mm) | 6 | 25 | 13 | 24 | 14 |
| Crank stroke (deg) | 105 | 87 | 59 | 92 | 95 |

## 3. Findings
1. **Wrapping happens in a band of object heights just below the proximal-distal joint.** Above that height the distal link or tip touches first, so there is no switch and only a pinch (about 40% of the test grid for every design). Below it the proximal link switches, but the distal link usually never reaches the object.
2. **Optimizing the link lengths roughly triples the wrap area (6% to 19%) and triples depth tolerance (14 to 41 mm).** C1 and C3 get there with a longer proximal link (74-75 mm), a short distal link (33-39 mm) and a long rocker c (about 49 mm).
3. **Small objects (under about 50 mm) are not wrapped by any design.** The finger base offset and tip stop at the centerline limit how deep the proximal link can close. Only C2 reaches 50 mm, by trading wrap area and transmission angle (mu_min 60 deg) for size coverage.
4. **Switching is mostly set by c/s, not by crank angle.** With mu near 90 deg, rho = c*sin(mu)/s is nearly flat over the stroke (spread under about 10%). The tuning knob is the rocker length c and where the pad touches. Contact near the base (small s) raises the force needed to switch. Over 99% of switched grasps in every design fall in the 0.3-3 window.
5. **Sensitivity (baseline, +/-10%):** coupler b is the most sensitive link. Shortening it by 15% or more drives the wrap area to zero, and +/-10% costs about 3-4 points. Link 6 length h (+10% costs 4 points), ground link d (+10% costs 3 points) and proximal length Lp (-10% costs 3.5 points, +10% gains 1 point) follow. The distal pivot offset g and distal length Ld matter little (under 1.5 points). Minimum transmission angle drops by about 13 deg when h is cut 10% and by about 10 deg when Lp grows 10%. For C1 the best values sit inside the +/-20% range for most links, so the optimizer found genuine interior optima. C1's wrap area drops quickly if h or b grow by more than 10%.
6. **Hand-off flags for the force half:** C1/C3 need about 24-25 mm of spring travel (compression), which is large. C2/C4 need an extension spring (the sign of the length change is opposite). The spring stroke, preload F_pre and rho are the quantities to carry into the force model.

## 4. Limits of this study
- The mechanism layout is my assumption of how the OmniPicker-style switch works. If your drawing differs (which link carries the spring, where link 6 attaches), change `config1` / `config2` and everything downstream still runs.
- Circular objects only. Flat or boxy objects will tend to behave like pinch grasps.
- No friction, no link thickness / interference check, no actuator limits.
- Wrap area is a fraction of a chosen test grid, so use it to compare designs, not as an absolute number. The grid also affects the ranking somewhat (heights above the proximal-distal joint count as pinch).
- Candidates came from a random search plus hill-climb with a modest budget. They are good designs, not proven global optima.

## 5. Files
- `figures/`: fig1 mechanism poses, fig2 trajectories and angles, fig3 adaptability maps, fig4 switching condition, fig5 link sweeps, fig6 sensitivity, fig7 candidate comparison.
- `data/`: candidate parameters, metrics, sweep results (CSV and JSON).
- `python/`: reference implementation that produced every number here (`gripper.py`, `run_all.py`, `make_figs.py`).
- `matlab/`: MATLAB port. Run `run_motion_adaptability.m` from inside `matlab/`; it prints a metrics line per candidate matching section 2 (B0 enclose 6.4%, C1 19.2%, ...) and writes figures to `matlab/out/`. **Verified in GNU Octave 11.3:** every candidate metric and every baseline link-sweep value matches the Python reference (max difference < 5e-4 percentage points). Outputs of that run are committed in `matlab/out/` and `matlab/candidate_metrics.csv`.
- `verify/verify_python.py`: re-runs the Python model on `data/candidates.json`, checks it reproduces `data/candidate_metrics.csv`, and runs the kinematic self-test (link-length closure ~1e-14 mm, config 1/config 2 continuity at the switch).
