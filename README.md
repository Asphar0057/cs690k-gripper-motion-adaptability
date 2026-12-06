# Spring-Switched Linkage Gripper: Motion & Adaptability

Robot Dynamics (CS 690K) final project. This is the motion and adaptability half: a design study of a spring-actuated linkage finger inspired by the AgiBot OmniPicker.

- Proposal: [`PROJECT_PROPOSAL.md`](PROJECT_PROPOSAL.md)
- Results and findings: [`RESULTS_motion_adaptability.md`](RESULTS_motion_adaptability.md)
- What every parameter and label means: [`PARAMETERS.md`](PARAMETERS.md)
- Presentation speaker script: [`PRESENTATION_SCRIPT.md`](PRESENTATION_SCRIPT.md)
- Slides (PowerPoint, fonts embedded, script in speaker notes): [`presentation/Motion_and_Adaptability_Parthav.pptx`](presentation/Motion_and_Adaptability_Parthav.pptx). Rebuild with `python presentation/build_pptx.py`.

## Layout
| Path | What |
|---|---|
| `matlab/` | MATLAB model (runs in MATLAB or GNU Octave). Entry point: `run_motion_adaptability.m` |
| `matlab/out/` | Figures and sweep CSV from a verified Octave 11.3 run |
| `python/` | Python reference implementation (`gripper.py` is the model) |
| `data/` | Candidate geometries (`candidates.json`), metrics, link sweeps |
| `figures/` | Report figures (fig1 to fig7) |
| `verify/` | Cross-check script for the Python model |

## Run
**MATLAB:** `cd matlab` then `run_motion_adaptability` (about 1 minute).

**Octave:**
```
cd matlab
octave --no-gui --eval "graphics_toolkit('qt'); set(0,'defaultfigurevisible','off'); run_motion_adaptability"
```

**Python check** (needs numpy and pandas):
```
python verify/verify_python.py
```
This should print `PASS`.

## Verification status
- Python model reproduces `data/candidate_metrics.csv` (max relative difference 3.5e-4, which is CSV rounding).
- Kinematic self-test: link-length closure error about 1e-14 mm, and config 1 and config 2 agree at the switch point.
- The MATLAB port, run in Octave 11.3, matches Python on all candidate metrics and all 72 baseline link-sweep points.

## Notes
- `python/run_all.py`, `python/opt.py` and `python/make_figs.py` are the original optimization and figure scripts. They expect intermediate `.pkl` files from the search runs, which are not included, and an absolute path (`/home/claude/work`). They are kept for reference. The final candidate geometries are in `data/candidates.json`.
- Force and feasibility (spring and statics, grip force, SolidWorks) are the other half of the project.
