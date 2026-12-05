"""Re-run the Python reference model on data/candidates.json and check it reproduces
data/candidate_metrics.csv. Also runs the kinematic self-test (link lengths, switch continuity).
Usage (from repo root):  python verify/verify_python.py
"""
import json, os, sys
import numpy as np, pandas as pd
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'python'))
import gripper as g

Ds = np.arange(15, 101, 5.0); Ys = np.arange(25, 106, 2.5)
C = json.load(open(os.path.join(ROOT, 'data', 'candidates.json')))
ref = pd.read_csv(os.path.join(ROOT, 'data', 'candidate_metrics.csv'), index_col=0)

def selftest(P):
    th2, S = g.free_travel(P)
    n = lambda a, b: np.linalg.norm(a - b, axis=-1)
    e1 = max(np.abs(n(S['A'], S['B']) - P['b']).max(), np.abs(n(S['B'], S['O4']) - P['c']).max(),
             np.abs(n(S['E'], S['G']) - P['h']).max(), np.abs(n(S['D'], S['G']) - P['g']).max(),
             np.abs(n(S['O2'], S['A']) - P['a']).max())
    k = len(th2) // 2
    S2 = g.config2(P, S['B'][k], S['D'][k], np.linspace(th2[k], th2[-1], 50), G_ref=S['G'][k])
    e2 = max(np.abs(n(S2['E'], S2['G']) - P['h']).max(), np.abs(n(S['D'][k], S2['G']) - P['g']).max())
    e3 = max(n(S2['T'][0], S['T'][k]), n(S2['G'][0], S['G'][k]))
    return e1, e2, e3

worst = 0.0; rows = []
for name, P in C.items():
    e = selftest(P)
    M, FT = g.grasp_map(P, Ds, Ys)
    s = g.summarize(P, M, FT, Ds, Ys)
    for col in ['frac_enclose', 'size_cover', 'depth_window', 'rho_med', 'mu_min', 'spring_stroke', 'stroke_th2']:
        r = ref.loc[name, col]; v = s[col]
        worst = max(worst, abs(v - r) / max(abs(r), 1e-9))
    rows.append(s)
    print(f"{name:20s} enclose {100*s['frac_enclose']:5.1f}%  size cover {100*s['size_cover']:5.1f}%  "
          f"depth {s['depth_window']:5.1f} mm  mu_min {s['mu_min']:5.1f}  rho_med {s['rho_med']:4.2f}  "
          f"spring {s['spring_stroke']:4.1f} mm  | selftest err {max(e):.1e} mm")
print(f"\nmax relative diff vs data/candidate_metrics.csv: {worst:.2e}  ->  {'PASS' if worst < 1e-3 else 'FAIL'}")
