import sys, json, pickle, numpy as np, pandas as pd
sys.path.insert(0,'/home/claude/work')
import gripper as g, opt

# ---- candidates ---------------------------------------------------------------------
res = pickle.load(open('res_good.pkl','rb'))
scored = sorted([(opt.OBJ['wrap_area'](opt.evaluate(P)), P) for P,_ in res if opt.valid(P, opt.evaluate(P))], key=lambda t:-t[0])
def robust(P):
    for L in ['a','b','c','d','h','g','Lp','Ld']:
        for sc in (0.9,1.1):
            Q=dict(P); Q[L]=P[L]*sc; Q['e']=min(Q['e'],Q['b']-5)
            if len(g.free_travel(Q)[0])<30: return False
    return True
B0 = next(P for v,P in scored if robust(P))
print('baseline start value', round(next(v for v,P in scored if P is B0),3))
ld = lambda f: pickle.load(open(f,'rb'))[1]
CAND = {'B0 baseline': B0,
        'C1 max wrap area': ld('climb_wrap_area_1.pkl'),
        'C2 wide size range': ld('climb_size_range_0.pkl'),
        'C3 reliable switch': ld('climb_reliable_0.pkl'),
        'C4 large-object': ld('climb_depth_tol_1.pkl')}
KEYS = ['x4','d','phid','a','b','c','Lp','Ld','e','ep','h','g','zeta','th2_open','span']
def clean(P):
    Q = {k: float(P[k]) for k in KEYS}; Q.update(sgnB=int(P['sgnB']), sgnG=int(P['sgnG']), t=float(P['t']))
    return Q
CAND = {k: clean(v) for k,v in CAND.items()}
json.dump(CAND, open('candidates.json','w'), indent=1)
pd.DataFrame(CAND).T.round(2).to_csv('candidates_params.csv')

# ---- self test: link lengths, continuity ----------------------------------------------
def selftest(P):
    th2, S = g.free_travel(P)
    n = lambda a,b: np.linalg.norm(a-b, axis=-1)
    e1 = max(np.abs(n(S['A'],S['B'])-P['b']).max(), np.abs(n(S['B'],S['O4'])-P['c']).max(),
             np.abs(n(S['E'],S['G'])-P['h']).max(), np.abs(n(S['D'],S['G'])-P['g']).max(),
             np.abs(n(S['O2'],S['A'])-P['a']).max())
    k = len(th2)//2
    Bc, Dc = S['B'][k], S['D'][k]
    th2b = np.linspace(th2[k], th2[-1], 50)
    S2 = g.config2(P, Bc, Dc, th2b, G_ref=S['G'][k])
    e2 = max(np.abs(n(S2['E'],S2['G'])-P['h']).max(), np.abs(n(Dc,S2['G'])-P['g']).max())
    e3 = max(n(S2['T'][0], S['T'][k]), n(S2['G'][0], S['G'][k]))      # continuity at the switch
    return e1, e2, e3
for k,P in CAND.items():
    print(k, 'selftest max errors (mm):', ['%.1e'%x for x in selftest(P)])

# ---- candidate maps -----------------------------------------------------------------------
rows=[]; maps={}
for k,P in CAND.items():
    M, FT = g.grasp_map(P, opt.Ds, opt.Ys)
    s = g.summarize(P, M, FT, opt.Ds, opt.Ys); s['name']=k
    rows.append(s); maps[k]=(M,FT)
df = pd.DataFrame(rows).set_index('name')
df.to_csv('candidate_metrics.csv', float_format='%.4g')
pickle.dump(maps, open('maps.pkl','wb'))
pd.set_option('display.width',250); pd.set_option('display.max_columns',40)
print(df[['frac_enclose','frac_wrap','frac_switch','frac_distal_first','size_cover','Dmin_wrap','Dmax_wrap','depth_window','switch_window','rho_med','mu_min','stroke_th2','spring_stroke','spring_sign','spring_consistent','Dmax_fit','th4_open','th4_close','beta_range']].round(2).T)

# ---- one-at-a-time sweeps (baseline and C1) -------------------------------------------------
LINKS = ['a','b','c','d','h','g','Lp','Ld']
scales = np.round(np.arange(0.80, 1.201, 0.05), 3)
out=[]
for cname in ['B0 baseline','C1 max wrap area']:
    P0 = CAND[cname]
    for L in LINKS:
        for sc in scales:
            P = dict(P0); P[L] = P0[L]*sc
            P['e'] = min(P['e'], P['b']-5)
            FT = g.free_travel(P)
            ok = len(FT[0]) >= 30
            if ok:
                M,_ = g.grasp_map(P, opt.Ds, opt.Ys, FT)
                s = g.summarize(P, M, FT, opt.Ds, opt.Ys)
            else:
                s = dict(frac_enclose=np.nan, size_cover=np.nan, mu_min=np.nan, switch_window=np.nan, depth_window=np.nan, stroke_th2=np.nan, spring_stroke=np.nan, frac_switch=np.nan, th4_close=np.nan, th4_open=np.nan)
            out.append(dict(design=cname, link=L, scale=sc, assembled=ok, **{k:s[k] for k in ['frac_enclose','size_cover','mu_min','switch_window','depth_window','stroke_th2','spring_stroke','frac_switch','th4_open','th4_close']}))
sw = pd.DataFrame(out); sw.to_csv('sweeps.csv', index=False, float_format='%.4g')
print(sw[sw.design=='B0 baseline'].pivot(index='scale', columns='link', values='frac_enclose').round(3))
print(sw[sw.design=='B0 baseline'].pivot(index='scale', columns='link', values='mu_min').round(0))
