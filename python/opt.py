import sys, numpy as np, pickle, time
sys.path.insert(0,'/home/claude/work')
import gripper as g
Ds = np.arange(15,101,5.0); Ys = np.arange(25,106,2.5)
KEYS = ['x4','d','phid','a','b','c','Lp','Ld','e','ep','h','g','zeta','th2_open','span']
LO = dict(x4=25,d=15,phid=-180,a=8,b=25,c=18,Lp=40,Ld=30,e=5,ep=-20,h=20,g=10,zeta=-30,th2_open=-360,span=80)
HI = dict(x4=60,d=80,phid=180,a=40,b=90,c=50,Lp=75,Ld=60,e=85,ep=20,h=70,g=35,zeta=30,th2_open=360,span=140)

def feasible(P):
    th2 = P['th2_open'] + np.linspace(0, P['span'], 141)
    S = g.config1(P, th2)
    if np.isnan(S['B']).any() or np.isnan(S['T']).any(): return False
    k = np.where(S['T'][:,0] <= P['t'])[0]
    n = k[0] if len(k) else len(th2)
    if n < 40: return False
    th4 = S['th4'][:n]
    if not np.all(np.diff(th4) > 0.02): return False
    if not (-25 <= th4[0] <= -3) or th4[-1] < 5: return False
    if S['mu'][:n].min() < 35 or S['mu'][:n].max() > 145: return False
    be = S['beta'][:n]
    if be.min() < -20 or be.max() > 100 or np.ptp(be) < 10: return False
    if not (5 <= P['e'] <= P['b']-5): return False
    return True

OBJ = {
 'wrap_area':  lambda s: s['frac_enclose'],
 'reliable':   lambda s: s['frac_enclose']*s['switch_window']*min(s['mu_min'],90)/90,
 'size_range': lambda s: s['size_cover'] + 0.1*s['frac_enclose'],
 'depth_tol':  lambda s: s['depth_window']/80.0 + s['frac_enclose'],
}

def evaluate(P):
    M, FT = g.grasp_map(P, Ds, Ys)
    return g.summarize(P, M, FT, Ds, Ys)

def valid(P, s):
    return s['spring_consistent'] and s['mu_min'] >= 35

def climb(P0, name, iters=500, seed=0):
    rng = np.random.default_rng(seed)
    f = OBJ[name]
    P = dict(P0); s = evaluate(P); best = f(s) if valid(P,s) else -1
    for it in range(iters):
        Q = dict(P)
        for k in KEYS:
            if rng.random() < 0.4:
                Q[k] = Q[k] + rng.normal()*0.05*(HI[k]-LO[k])*(0.5 if it > iters//2 else 1)
                lo, hi = LO[k], HI[k]
                if k == 'e': hi = Q['b']-5
                Q[k] = float(np.clip(Q[k], lo, hi))
        if not feasible(Q): continue
        sq = evaluate(Q)
        if not valid(Q, sq): continue
        v = f(sq)
        if v > best:
            P, s, best = Q, sq, v
    return P, s, best

if __name__ == '__main__':
    name, seed = sys.argv[1], int(sys.argv[2])
    res = pickle.load(open('res_good.pkl','rb'))
    # re-rank the random-screened designs with the new metrics and start from the best few
    scored = []
    for P,_ in res:
        s = evaluate(P)
        if valid(P,s): scored.append((OBJ[name](s), P))
    scored.sort(key=lambda t: -t[0])
    P0 = scored[seed % 3][1]
    t0 = time.time()
    P, s, b = climb(P0, name, iters=int(sys.argv[3]), seed=seed)
    pickle.dump((name, P, s, b, scored[seed%3][0]), open(f'climb_{name}_{seed}.pkl','wb'))
    print(name, seed, 'start', round(scored[seed%3][0],4), 'end', round(b,4), round(time.time()-t0), 's', flush=True)
