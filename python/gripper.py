"""Motion & adaptability model of a spring-switched linkage finger (planar, mm / deg).

Layout (one finger; the other is its mirror image about the centerline x = 0):
  O4 = (x4, 0)  finger base pivot.  Finger line leaves O4 at angle psi4 (theta4 = psi4 - 90 deg,
                theta4 > 0 means tilted toward the centerline).
  O2 = O4 + d*(cos phid, sin phid)   crank pivot (driven, angle th2).
  A  = O2 + a*u(th2)                 crank pin.
  B  = on the finger line at distance c from O4, with |AB| = b   (coupler 3, spring-loaded)
  D  = O4 + Lp*u(psi4)               proximal/distal joint.
  E  = point on the coupler (distance (b-e) from B along B->A, offset ep sideways).
  G  = |E G| = h (link 6) and |D G| = g (on the distal link, angle zeta off the distal axis).
  T  = D + Ld*u(psi5)                fingertip.

Config 1 (spring rigid, before contact): crank -> coupler -> finger (4-bar O2-A-B-O4);
  link 6 + distal ride along, so the finger curls as a six-bar of one DOF.
Config 2 (after the proximal link is stopped by the object): B and D are frozen, the
  coupler spring yields (length changes) and the coupler turns about B.  The remaining
  loop B-E-G-D is a second four-bar whose ground is the stopped proximal link.
"""
import numpy as np

D2R = np.pi / 180.0

BASE = dict(x4=50.0, d=40.0, phid=-110.0, a=18.0, b=45.0, c=30.0, Lp=62.0, Ld=50.0,
            e=25.0, ep=8.0, h=40.0, g=18.0, zeta=0.0, sgnB=1, sgnG=1,
            th2_open=0.0, span=110.0, t=4.0)


def circ(p0, r0, p1, r1, sgn):
    """Intersection of circle(p0,r0) and circle(p1,r1); NaN where none. p0,p1: (...,2)."""
    p0 = np.asarray(p0, float); p1 = np.asarray(p1, float)
    p0, p1 = np.broadcast_arrays(p0, p1)
    dv = p1 - p0
    dd = np.hypot(dv[..., 0], dv[..., 1])
    with np.errstate(invalid="ignore", divide="ignore"):
        aa = (r0 ** 2 - r1 ** 2 + dd ** 2) / (2 * dd)
        hh2 = r0 ** 2 - aa ** 2
        hh = np.sqrt(np.where(hh2 >= 0, hh2, np.nan))
        ux = dv / dd[..., None]
    pm = p0 + aa[..., None] * ux
    pp = np.stack([-ux[..., 1], ux[..., 0]], -1)
    return pm + sgn * hh[..., None] * pp


def unit(v):
    return v / np.hypot(v[..., 0], v[..., 1])[..., None]


def perp(v):
    return np.stack([-v[..., 1], v[..., 0]], -1)


def pts(P):
    O4 = np.array([P["x4"], 0.0])
    O2 = O4 + P["d"] * np.array([np.cos(P["phid"] * D2R), np.sin(P["phid"] * D2R)])
    return O2, O4


def _distal(P, E, D, sgnG=None):
    G = circ(E, P["h"], D, P["g"], P["sgnG"] if sgnG is None else sgnG)
    psi5 = np.arctan2(G[..., 1] - D[..., 1], G[..., 0] - D[..., 0]) - P["zeta"] * D2R
    u5 = np.stack([np.cos(psi5), np.sin(psi5)], -1)
    return G, psi5, D + P["Ld"] * u5


def config1(P, th2):
    """Free closing: six-bar with spring rigid.  th2 in deg (array)."""
    th = np.atleast_1d(np.asarray(th2, float)) * D2R
    O2, O4 = pts(P)
    A = O2 + P["a"] * np.stack([np.cos(th), np.sin(th)], -1)
    B = circ(A, P["b"], O4, P["c"], P["sgnB"])
    uf = (B - O4) / P["c"]
    psi4 = np.arctan2(uf[..., 1], uf[..., 0])
    D = O4 + P["Lp"] * uf
    s = (A - B) / P["b"]
    E = B + (P["b"] - P["e"]) * s - P["ep"] * perp(s)
    G, psi5, T = _distal(P, E, D)
    # transmission angle at B between BA and B->O4
    cosmu = np.sum((A - B) * (O4 - B), -1) / (P["b"] * P["c"])
    mu = np.degrees(np.arccos(np.clip(cosmu, -1, 1)))
    return dict(th2=np.degrees(th), A=A, B=B, D=D, E=E, G=G, T=T, O2=O2, O4=O4,
                th4=np.degrees(psi4) - 90.0,
                beta=np.degrees(np.unwrap(psi5 - psi4)),  # distal relative to proximal (deg)
                mu=mu)


def config2(P, Bc, Dc, th2, G_ref=None):
    """Proximal link stopped (B, D frozen); spring yields; loop B-E-G-D drives the distal."""
    th = np.atleast_1d(np.asarray(th2, float)) * D2R
    O2, O4 = pts(P)
    A = O2 + P["a"] * np.stack([np.cos(th), np.sin(th)], -1)
    Bc = np.broadcast_to(np.asarray(Bc, float), A.shape)
    Dc = np.broadcast_to(np.asarray(Dc, float), A.shape)
    s = unit(A - Bc)
    E = Bc + (P["b"] - P["e"]) * s - P["ep"] * perp(s)
    sg = P["sgnG"]
    if G_ref is not None:  # keep the branch that matches config 1 at the switch point
        g0 = [circ(E[0], P["h"], Dc[0], P["g"], k) for k in (1, -1)]
        sg = 1 if np.linalg.norm(g0[0] - G_ref) <= np.linalg.norm(g0[1] - G_ref) else -1
    G, psi5, T = _distal(P, E, Dc, sg)
    dl = np.linalg.norm(A - Bc, axis=-1) - P["b"]       # spring length change (mm), <0 = compressed
    d4 = Dc - O4
    psi4 = np.arctan2(d4[..., 1], d4[..., 0])
    return dict(th2=np.degrees(th), A=A, E=E, G=G, T=T, D=Dc, B=Bc, dl=dl,
                beta=np.degrees(np.unwrap(psi5 - psi4)))


def seg_dist(C, P0, P1):
    d = P1 - P0
    L2 = np.sum(d * d, -1)
    s = np.clip(np.sum((C - P0) * d, -1) / L2, 0, 1)
    Q = P0 + s[..., None] * d
    return np.linalg.norm(C - Q, axis=-1), Q, s


def free_travel(P, n=441):
    """Crank grid and config-1 states over the usable stroke (assembled, tip short of centerline)."""
    th2 = P["th2_open"] + np.linspace(0, P["span"], n)
    S = config1(P, th2)
    ok = ~(np.isnan(S["B"]).any(-1) | np.isnan(S["T"]).any(-1))
    ok &= S["T"][:, 0] > P["t"]            # fingertip must stay clear of the mirror finger
    bad = np.where(~ok)[0]
    k = bad[0] if len(bad) else n          # first unusable sample ends the stroke
    return th2[:k], {key: (v[:k] if isinstance(v, np.ndarray) and v.shape[:1] == (n,) else v)
                     for key, v in S.items()}


# categories of one grasp attempt
CAT = {0: "too large (does not fit open)", 1: "no contact in stroke",
       2: "distal/tip-first (pinch, no switch)", 3: "switched, distal never touches",
       4: "switched + wrapped (2 contacts per finger)"}


def grasp(P, FT, Dobj, yo):
    """Close on a circular object (diameter Dobj, centre (0,yo)).  FT = free_travel(P)."""
    th2, S = FT
    C = np.array([0.0, yo]); R = Dobj / 2.0; rr = R + P["t"]
    O4 = S["O4"]
    n = len(th2)
    O4a = np.broadcast_to(O4, (n, 2))
    fp, Qp, sp = seg_dist(C, O4a, S["D"])
    fd, Qd, sd = seg_dist(C, S["D"], S["T"])
    fp = fp - rr; fd = fd - rr
    f = np.minimum(fp, fd)
    out = dict(cat=0, th2c=np.nan, rho=np.nan, spread=np.nan, enclose=False, dl=np.nan,
               sc=np.nan, mu_c=np.nan)
    if f[0] <= 0:
        return out
    hit = np.where(f <= 0)[0]
    if len(hit) == 0:
        out["cat"] = 1
        return out
    k = hit[0]
    w = f[k - 1] / (f[k - 1] - f[k])
    th2c = th2[k - 1] + w * (th2[k] - th2[k - 1])
    prox_first = fp[k] <= fd[k]
    out["th2c"] = th2c
    if not prox_first:
        out["cat"] = 2
        return out
    # --- switching: state at contact (config 1 at th2c) -------------------------------
    S1 = config1(P, th2c)
    Bc, Dc = S1["B"][0], S1["D"][0]
    uf = (Dc - O4) / P["Lp"]
    sc = float(np.clip(np.dot(C - O4, uf), 0, P["Lp"]))        # contact arm on the finger
    mu = S1["mu"][0]
    out.update(sc=sc, mu_c=mu, rho=P["c"] * np.sin(mu * D2R) / max(sc, 1e-6))
    P1 = O4 + sc * uf
    # --- config 2 from th2c to the end of the stroke ---------------------------------
    th2_end = th2[-1]
    th2b = np.linspace(th2c, th2_end, 200)
    S2 = config2(P, Bc, Dc, th2b, G_ref=S1["G"][0])
    okk = ~(np.isnan(S2["T"]).any(-1)) & (S2["T"][:, 0] > P["t"])
    bad = np.where(~okk)[0]
    m = bad[0] if len(bad) else len(th2b)
    if m < 2:
        out["cat"] = 3
        return out
    d2, Q2, s2 = seg_dist(C, S2["D"][:m], S2["T"][:m])
    f2 = d2 - rr
    h2 = np.where(f2 <= 0)[0]
    if len(h2) == 0:
        out["cat"] = 3
        return out
    j = h2[0]
    if j == 0:
        out["cat"] = 3
        return out
    w = f2[j - 1] / (f2[j - 1] - f2[j])
    Q = Q2[j - 1] + w * (Q2[j] - Q2[j - 1])
    dls = S2["dl"][: j + 1]
    out["dl"] = float(dls[np.argmax(np.abs(dls))])   # signed spring length change (mm)
    psi_p = np.degrees(np.arctan2(P1[1] - yo, P1[0] - 0.0))
    psi_d = np.degrees(np.arctan2(Q[1] - yo, Q[0] - 0.0))
    angs = np.sort(np.mod([psi_p, psi_d, 180 - psi_p, 180 - psi_d], 360))
    gaps = np.diff(np.r_[angs, angs[0] + 360])
    out["cat"] = 4
    out["spread"] = abs(psi_p - psi_d)
    out["enclose"] = bool(gaps.max() < 180.0)
    return out


def grasp_map(P, Ds, Ys, FT=None):
    FT = FT or free_travel(P)
    keys = ["cat", "rho", "spread", "enclose", "dl", "th2c", "sc", "mu_c"]
    M = {k: np.full((len(Ys), len(Ds)), np.nan) for k in keys}
    for i, y in enumerate(Ys):
        for j, Dd in enumerate(Ds):
            r = grasp(P, FT, Dd, y)
            for k in keys:
                M[k][i, j] = r[k]
    return M, FT


def summarize(P, M, FT, Ds, Ys, rho_lo=0.3, rho_hi=3.0):
    th2, S = FT
    cat = M["cat"]
    dy = Ys[1] - Ys[0]
    sw = (cat >= 3)
    wrap = (cat == 4)
    enc = wrap & (M["enclose"] == 1)
    rho = M["rho"]
    win = sw & (rho >= rho_lo) & (rho <= rho_hi)
    cols = enc.any(0)                       # sizes that can be wrapped at some depth
    nD = len(Ds)
    h50 = int(np.argmin(np.abs(Ys - 50.0)))
    fits = np.where(cat[h50] >= 1)[0]
    dl = M["dl"][np.isfinite(M["dl"])]
    return dict(
        frac_enclose=enc.mean(), frac_wrap=wrap.mean(), frac_switch=sw.mean(),
        frac_distal_first=(cat == 2).mean(), frac_noncontact=(cat == 1).mean(),
        size_cover=cols.mean(),
        Dmin_wrap=(Ds[cols].min() if cols.any() else np.nan),
        Dmax_wrap=(Ds[cols].max() if cols.any() else np.nan),
        depth_window=(enc[:, cols].sum(0).mean() * dy if cols.any() else 0.0),
        switch_window=(win.sum() / max(sw.sum(), 1)),
        rho_med=(np.nanmedian(rho[sw]) if sw.any() else np.nan),
        spread_mean=(np.nanmean(M["spread"][wrap]) if wrap.any() else np.nan),
        mu_min=float(S["mu"].min()), mu_max=float(S["mu"].max()),
        th4_open=float(S["th4"][0]), th4_close=float(S["th4"][-1]),
        stroke_th2=float(th2[-1] - th2[0]),
        tip_open_x=float(S["T"][0, 0]), tip_close_x=float(S["T"][-1, 0]),
        Dmax_fit=(float(Ds[fits.max()]) if len(fits) else np.nan),
        spring_stroke=(float(np.abs(dl).max()) if len(dl) else 0.0),
        spring_sign=(float(np.sign(np.median(dl))) if len(dl) else 0.0),
        spring_consistent=(bool(len(dl) == 0 or (dl >= -1e-9).all() or (dl <= 1e-9).all())),
        beta_range=float(np.ptp(S["beta"])),
    )
