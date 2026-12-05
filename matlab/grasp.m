function r = grasp(P, th2, S, Dobj, yo)
% Close on a circular object (diameter Dobj, centre (0,yo)).
% cat: 0 too large | 1 no contact | 2 distal/tip first (no switch) | 3 switched, distal never touches
%      4 switched + wrapped.   enclose = frictionless form-closure test on the contact normals.
C = [0, yo];  rr = Dobj/2 + P.t;  O4 = S.O4;
r = struct('cat',0,'th2c',NaN,'rho',NaN,'spread',NaN,'enclose',0,'dl',NaN,'sc',NaN,'mu_c',NaN);
fp = seg_dist(C, O4, S.D) - rr;
fd = seg_dist(C, S.D, S.T) - rr;
f  = min(fp, fd);
if f(1) <= 0, return; end
k = find(f <= 0, 1, 'first');
if isempty(k), r.cat = 1; return; end
w = f(k-1) / (f(k-1) - f(k));
th2c = th2(k-1) + w * (th2(k) - th2(k-1));
r.th2c = th2c;
if fp(k) > fd(k), r.cat = 2; return; end
% ---- switching: state at contact ----
S1 = config1(P, th2c);
Bc = S1.B(1,:);  Dc = S1.D(1,:);
uf = (Dc - O4) / P.Lp;
sc = min(max(dot(C - O4, uf), 0), P.Lp);
mu = S1.mu(1);
r.sc = sc;  r.mu_c = mu;  r.rho = P.c * sind(mu) / max(sc, 1e-6);
P1 = O4 + sc * uf;
% ---- config 2 from th2c to the end of the stroke ----
th2b = linspace(th2c, th2(end), 200)';
S2 = config2(P, Bc, Dc, th2b, S1.G(1,:));
okk = ~any(isnan(S2.T), 2) & (S2.T(:,1) > P.t);
bad = find(~okk, 1, 'first');
if isempty(bad), m = numel(th2b); else, m = bad - 1; end
if m < 2, r.cat = 3; return; end
[d2, Q2] = seg_dist(C, Dc, S2.T(1:m, :));
f2 = d2 - rr;
j = find(f2 <= 0, 1, 'first');
if isempty(j) || j == 1, r.cat = 3; return; end
w = f2(j-1) / (f2(j-1) - f2(j));
Q = Q2(j-1, :) + w * (Q2(j, :) - Q2(j-1, :));
dls = S2.dl(1:j);  [~, im] = max(abs(dls));  r.dl = dls(im);
psi_p = atan2d(P1(2) - yo, P1(1));
psi_d = atan2d(Q(2)  - yo, Q(1));
angs = sort(mod([psi_p, psi_d, 180 - psi_p, 180 - psi_d], 360));
gaps = diff([angs, angs(1) + 360]);
r.cat = 4;  r.spread = abs(psi_p - psi_d);  r.enclose = double(max(gaps) < 180);
end
