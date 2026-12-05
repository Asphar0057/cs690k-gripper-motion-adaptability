import sys, json, pickle, numpy as np, pandas as pd
sys.path.insert(0,'/home/claude/work')
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap, BoundaryNorm
from matplotlib.patches import Patch, Circle
import gripper as g, opt

C = json.load(open('candidates.json')); maps = pickle.load(open('maps.pkl','rb'))
sw = pd.read_csv('sweeps.csv'); met = pd.read_csv('candidate_metrics.csv', index_col=0)
INK, INK2, GRID = '#191919', '#666666', '#e5e5e5'
SER = ['#257de0','#f47230','#00b894','#f2a600','#ee7fac']      # categorical slots 1-5
plt.rcParams.update({'font.size':9,'axes.edgecolor':'#bbbbbb','axes.labelcolor':INK2,'xtick.color':INK2,'ytick.color':INK2,
    'text.color':INK,'axes.titlesize':10,'axes.titleweight':'bold','axes.spines.top':False,'axes.spines.right':False,
    'axes.grid':True,'grid.color':GRID,'grid.linewidth':0.6,'axes.axisbelow':True,'figure.dpi':150,'savefig.dpi':200})
Ds, Ys = opt.Ds, opt.Ys
names = list(C)

def best_example(name):
    M,_ = maps[name]; cat=M['cat']; enc=(cat==4)&(M['enclose']==1)
    idx = np.argwhere(enc)
    # most central wrapped example: median size/depth of enclosing cells
    i,j = idx[np.argsort(np.abs(Ds[idx[:,1]]-np.median(Ds[idx[:,1]]))+np.abs(Ys[idx[:,0]]-np.median(Ys[idx[:,0]])))[0]]
    return Ds[j], Ys[i]

def draw_links(ax, P, S, k=0, col='#8a8a8a', alpha=1.0, finger_col=None, lw=2.4, mirror=True, links=True):
    O2,O4 = S['O2'],S['O4']
    pt = lambda key: np.asarray(S[key])[k]
    A,B,D,T = pt('A'),pt('B'),pt('D'),pt('T')
    E = pt('E'); G = pt('G')
    if links:
        for p,q in [(O2,A),(A,B),(E,G)]:
            ax.plot([p[0],q[0]],[p[1],q[1]], color=col, lw=1.2, alpha=alpha, zorder=3)
        ax.plot(*zip(D,G), color=col, lw=1.2, alpha=alpha, zorder=3)
        for p in (O2,O4): ax.plot(*p,'o',ms=4,color=INK2,zorder=5)
        for p in (A,B,E,G): ax.plot(*p,'o',ms=2.5,color=col,alpha=alpha,zorder=4)
    fc = finger_col or SER[0]
    ax.plot([O4[0],D[0]],[O4[1],D[1]], color=SER[0], lw=lw+1, alpha=alpha, solid_capstyle='round', zorder=4)
    ax.plot([D[0],T[0]],[D[1],T[1]], color=finger_col or SER[0], lw=lw+1, alpha=alpha, solid_capstyle='round', zorder=4)
    if mirror:
        for p,q in [(O4,D),(D,T)]:
            ax.plot([-p[0],-q[0]],[p[1],q[1]], color=SER[0], lw=lw+1, alpha=alpha*0.45, solid_capstyle='round', zorder=2)

# ---------------- Fig 1: mechanism poses -----------------------------------------------------------
P = C['C1 max wrap area']; FT = g.free_travel(P); th2,S = FT
Dex, yex = best_example('C1 max wrap area')
fig, axs = plt.subplots(1,3, figsize=(13,4.4))
ax = axs[0]
for k,al in zip([0, len(th2)//3, 2*len(th2)//3, len(th2)-1],[0.35,0.5,0.7,1.0]):
    draw_links(ax,P,S,k,alpha=al, links=(k in (0,len(th2)-1)))
ax.set_title('(a) Config 1: free closing\n(open → closed, 4 snapshots)', loc='left')
# (b) contact instant and (c) after switch
r = g.grasp(P, FT, Dex, yex)
S1 = g.config1(P, r['th2c'])
ax = axs[1]; draw_links(ax,P,S1,0); ax.add_patch(Circle((0,yex),Dex/2,fc='#f2f2f2',ec=INK2,lw=1,zorder=1))
ax.set_title(f'(b) First contact on the proximal link\n(object Ø{Dex:.0f} mm, centre {yex:.0f} mm up): switch', loc='left')
th2b = np.linspace(r['th2c'], th2[-1], 200)
S2 = g.config2(P, S1['B'][0], S1['D'][0], th2b, G_ref=S1['G'][0])
d2,_,_ = g.seg_dist(np.array([0,yex]), S2['D'], S2['T'])
j = np.argmax(d2 - (Dex/2+P['t']) <= 0)
S2['O2'],S2['O4'] = S1['O2'],S1['O4']
ax = axs[2]
draw_links(ax,P,S1,0,alpha=0.35,links=False,mirror=False)
draw_links(ax,P,S2,j,finger_col=SER[1]); ax.add_patch(Circle((0,yex),Dex/2,fc='#f2f2f2',ec=INK2,lw=1,zorder=1))
ax.set_title('(c) Config 2: proximal link held, distal link\nwraps (orange) until it touches', loc='left')
for ax in axs:
    ax.set_aspect('equal'); ax.set_xlim(-110,110); ax.set_ylim(-45,125); ax.set_xlabel('x (mm)')
axs[0].set_ylabel('y (mm)')
fig.text(0.01,0.01,'Design C1. Faint finger on the left is the mirror finger. Thin grey lines: crank, coupler (spring link), link 6.',color=INK2,fontsize=8)
fig.tight_layout(rect=(0,0.03,1,1)); fig.savefig('figs/fig1_mechanism.png'); plt.close(fig)

# ---------------- Fig 2: fingertip trajectories & angles --------------------------------------------
fig, axs = plt.subplots(1,2, figsize=(10.5,4.6))
ax = axs[0]
ax.plot(S['T'][:,0], S['T'][:,1], color=SER[0], lw=2.6, label='Config 1 tip path (free closing)', zorder=4)
for i,kk in enumerate(np.linspace(8,len(th2)-8,6).astype(int)):
    th2b = np.linspace(th2[kk], th2[-1], 120)
    S2 = g.config2(P, S['B'][kk], S['D'][kk], th2b, G_ref=S['G'][kk])
    okk = ~np.isnan(S2['T']).any(1) & (S2['T'][:,0] > P['t'])
    m = okk.argmin() if (~okk).any() else len(okk)
    ax.plot(S2['T'][:m,0], S2['T'][:m,1], color=SER[1], lw=1.4, label='Config 2 tip path after a switch' if i==0 else None, zorder=3)
    ax.plot(*S['T'][kk],'o',ms=5,color=SER[0],mec='white',mew=1,zorder=5, label='Switch point' if i==0 else None)
ax.plot(S['D'][:,0], S['D'][:,1], color=INK2, lw=1.2, ls='--', label='Proximal/distal joint path')
ax.set_aspect('equal'); ax.set_xlabel('x (mm)'); ax.set_ylabel('y (mm)'); ax.set_title('(a) Fingertip trajectories', loc='left')
ax.legend(frameon=False, fontsize=8, loc='upper center', bbox_to_anchor=(0.5,-0.18), ncol=2)
ax = axs[1]
ax.plot(th2, S['th4'], color=SER[0], lw=2.2, label='Proximal angle θ4 (deg, + = inward)')
ax.plot(th2, S['beta'], color=SER[1], lw=2.2, label='Distal angle β rel. to proximal (deg)')
ax.plot(th2, S['mu'], color=SER[2], lw=2.2, label='Transmission angle μ at B (deg)')
ax.axhline(35, color=INK2, lw=0.9, ls=':'); ax.text(th2[0], 37, 'μ ≥ 35° design limit', fontsize=8, color=INK2)
ax.set_xlabel('Crank angle θ2 (deg)'); ax.set_ylabel('Angle (deg)'); ax.set_title('(b) Config 1 joint angles and transmission angle', loc='left')
ax.set_ylim(-30,110)
ax.legend(frameon=False, fontsize=8, loc='upper center', bbox_to_anchor=(0.5,-0.18), ncol=1)
fig.tight_layout(); fig.savefig('figs/fig2_trajectories.png'); plt.close(fig)

# ---------------- Fig 3: adaptability maps ---------------------------------------------------------------
cols = ['#e6e6e6','#bdbdbd',SER[1],'#bcd9f7','#7db3ee',SER[0]]
cmap = ListedColormap(cols); norm = BoundaryNorm(np.arange(-0.5,6.5,1), cmap.N)
fig, axs = plt.subplots(1,3, figsize=(12,4.6), sharey=True)
for ax,nm in zip(axs,['B0 baseline','C1 max wrap area','C2 wide size range']):
    M,_ = maps[nm]; cat = M['cat'].copy()
    code = cat.copy(); code[(cat==4)&(M['enclose']==1)] = 5; code[(cat==4)&(M['enclose']!=1)] = 4; code[cat==3]=3
    ax.pcolormesh(np.r_[Ds-2.5,Ds[-1]+2.5], np.r_[Ys-1.25,Ys[-1]+1.25], code, cmap=cmap, norm=norm, edgecolors='white', linewidth=0.3)
    ax.set_title(f"{nm}\nenclosing wrap: {100*met.loc[nm,'frac_enclose']:.0f}% of grid", loc='left'); ax.set_xlabel('Object diameter (mm)'); ax.grid(False)
axs[0].set_ylabel('Object centre height above palm (mm)')
lab = ['Too large to fit open','No contact in stroke','Tip/distal first: pinch only (no switch)','Switched, distal never touches','Switched + wrapped (not enclosing)','Switched + enclosing wrap']
fig.legend(handles=[Patch(fc=c,ec='#999999',lw=0.5,label=l) for c,l in zip(cols,lab)], ncol=3, loc='lower center', frameon=False, fontsize=8.5)
fig.tight_layout(rect=(0,0.12,1,1)); fig.savefig('figs/fig3_adaptability_maps.png'); plt.close(fig)

# ---------------- Fig 4: switching condition ---------------------------------------------------------------
fig, ax = plt.subplots(figsize=(7.5,4.6))
ax.axhspan(0.3,3,color='#eef4fb',zorder=0); ax.text(5.5,3.3,'reliable window 0.3 ≤ ρ ≤ 3',fontsize=8,color=INK2)
for nm,colr,lab in [('B0 baseline',SER[0],'B0'),('C1 max wrap area',SER[1],'C1'),('C2 wide size range',SER[2],'C2')]:
    Pn = C[nm]; th2n,Sn = g.free_travel(Pn); sn = np.sin(np.radians(Sn['mu']))
    sc = np.linspace(8, Pn['Lp'], 100)
    lo = Pn['c']*sn.min()/sc; hi = Pn['c']*sn.max()/sc
    ax.fill_between(sc, lo, hi, color=colr, alpha=0.25, lw=0)
    ax.plot(sc, 0.5*(lo+hi), color=colr, lw=2.2, label=f"{lab} (μ {Sn['mu'].min():.0f}–{Sn['mu'].max():.0f}°, c = {Pn['c']:.0f} mm)")
ax.set_yscale('log'); ax.set_xlabel('Contact arm s from O4 along the proximal link (mm)'); ax.set_ylabel('Switch-force ratio ρ = c·sin μ / s')
ax.set_title('Switching condition: contact force needed to open the spring link', loc='left'); ax.legend(frameon=False, fontsize=8)
fig.text(0.01,0.01,'ρ = pad force that opens the spring link / spring preload. Shaded band around each line = spread over the whole stroke (because μ changes).', color=INK2, fontsize=8)
fig.tight_layout(rect=(0,0.04,1,1)); fig.savefig('figs/fig4_switching_condition.png'); plt.close(fig)

# ---------------- Fig 5: link sweeps -----------------------------------------------------------------------------------
fig, axs = plt.subplots(2,4, figsize=(12,5.4), sharey=True)
LNAME = dict(a='crank a', b='coupler b', c='rocker c', d='ground d', h='link 6 h', g='distal pivot g', Lp='proximal Lp', Ld='distal Ld')
for ax,L in zip(axs.ravel(), ['a','b','c','d','h','g','Lp','Ld']):
    for d_,colr,lab in [('B0 baseline',SER[0],'B0 baseline'),('C1 max wrap area',SER[1],'C1 optimized')]:
        q = sw[(sw.design==d_)&(sw.link==L)].sort_values('scale')
        ax.plot((q.scale-1)*100, 100*q.frac_enclose, '-o', ms=3.5, lw=1.8, color=colr, label=lab)
    ax.set_title(LNAME[L], loc='left'); ax.set_xlim(-21,21)
for ax in axs[1]: ax.set_xlabel('Change in link length (%)')
for ax in axs[:,0]: ax.set_ylabel('Enclosing wrap area (%)')
axs[0,0].legend(frameon=False, fontsize=8)
fig.text(0.01,0.005,'Gaps = linkage no longer assembles (or stroke < 30 samples). One link changed at a time; all others held at the design values.', color=INK2, fontsize=8)
fig.tight_layout(rect=(0,0.03,1,1)); fig.savefig('figs/fig5_link_sweeps.png'); plt.close(fig)

# ---------------- Fig 6: sensitivity (tornado, +/-10%) -----------------------------------------------------------------
def tor(design, col):
    r=[]
    for L in ['a','b','c','d','h','g','Lp','Ld']:
        q = sw[(sw.design==design)&(sw.link==L)].set_index('scale')
        f=lambda s,c: q.loc[s,c]
        r.append((L, 100*(f(0.9,'frac_enclose')-f(1.0,'frac_enclose')), 100*(f(1.1,'frac_enclose')-f(1.0,'frac_enclose')),
                     f(0.9,'mu_min')-f(1.0,'mu_min'), f(1.1,'mu_min')-f(1.0,'mu_min')))
    return pd.DataFrame(r, columns=['L','e_lo','e_hi','m_lo','m_hi']).set_index('L')
T = tor('B0 baseline', SER[0])
fig, axs = plt.subplots(1,2, figsize=(10.5,4.2))
order = (T.e_lo.abs()+T.e_hi.abs()).sort_values().index
y = np.arange(len(order))
axs[0].barh(y+0.18, T.loc[order,'e_lo'], 0.34, color=SER[2], label='−10% length')
axs[0].barh(y-0.18, T.loc[order,'e_hi'], 0.34, color=SER[1], label='+10% length')
axs[0].set_yticks(y); axs[0].set_yticklabels([LNAME[i] for i in order]); axs[0].axvline(0,color=INK2,lw=0.8)
axs[0].set_xlabel('Change in enclosing wrap area (percentage points)'); axs[0].set_title('(a) Effect on wrap area', loc='left'); axs[0].legend(frameon=False, fontsize=8)
order2 = (T.m_lo.abs()+T.m_hi.abs()).sort_values().index; y2=np.arange(len(order2))
axs[1].barh(y2+0.18, T.loc[order2,'m_lo'], 0.34, color=SER[2]); axs[1].barh(y2-0.18, T.loc[order2,'m_hi'], 0.34, color=SER[1])
axs[1].set_yticks(y2); axs[1].set_yticklabels([LNAME[i] for i in order2]); axs[1].axvline(0,color=INK2,lw=0.8)
axs[1].set_xlabel('Change in minimum transmission angle μ (deg)'); axs[1].set_title('(b) Effect on transmission quality', loc='left')
fig.text(0.01,0.01,'Baseline B0, one link at a time. No bar = no change, or the linkage does not assemble at that length.', color=INK2, fontsize=8)
fig.tight_layout(rect=(0,0.04,1,1)); fig.savefig('figs/fig6_sensitivity.png'); plt.close(fig)

# ---------------- Fig 7: candidate comparison ------------------------------------------------------------------------------------
panels = [('frac_enclose','Enclosing wrap area (% of grid)',100),('size_cover','Object sizes wrappable (%)',100),('depth_window','Depth tolerance (mm)',1),
          ('rho_med','Median switch-force ratio ρ',1),('mu_min','Min transmission angle (deg)',1),('spring_stroke','Spring stroke needed (mm)',1)]
short = ['B0','C1','C2','C3','C4']
fig, axs = plt.subplots(2,3, figsize=(11.5,5.6))
for ax,(k,tt,sc_) in zip(axs.ravel(), panels):
    v = met[k].values*sc_
    b = ax.bar(short, v, color=SER, width=0.62)
    for r_,vv in zip(b,v): ax.text(r_.get_x()+r_.get_width()/2, vv, (f'{vv:.2f}' if k=='rho_med' else f'{vv:.0f}'), ha='center', va='bottom', fontsize=8, color=INK)
    ax.set_title(tt, loc='left', fontsize=9); ax.grid(axis='x', visible=False)
fig.text(0.01,0.01,'B0 baseline · C1 max wrap area · C2 wide size range · C3 reliable switch · C4 large-object. Test grid: Ø15–100 mm, centre height 25–105 mm.', color=INK2, fontsize=8)
fig.tight_layout(rect=(0,0.03,1,1)); fig.savefig('figs/fig7_candidates.png'); plt.close(fig)
print('example', Dex, yex, r)
