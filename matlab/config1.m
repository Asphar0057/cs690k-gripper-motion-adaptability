function S = config1(P, th2)
% CONFIG 1 (spring rigid, before contact): crank -> coupler -> finger, six-bar of one DOF.
% th2 in degrees (vector). Angles returned in degrees.
th = th2(:) * pi/180;
[O2, O4] = base_points(P);
A  = O2 + P.a * [cos(th), sin(th)];
B  = circ_int(A, P.b, O4, P.c, P.sgnB);
uf = (B - O4) / P.c;
psi4 = atan2(uf(:,2), uf(:,1));
D  = O4 + P.Lp * uf;
s  = (A - B) / P.b;
sp = [-s(:,2), s(:,1)];
E  = B + (P.b - P.e) * s - P.ep * sp;
[G, psi5, T] = distal_link(P, E, D, P.sgnG);
cosmu = sum((A - B) .* (O4 - B), 2) / (P.b * P.c);
mu = acosd(max(min(cosmu, 1), -1));
rel = psi5 - psi4;  beta = nan(size(rel));
ok = ~isnan(rel);   beta(ok) = unwrap(rel(ok));
S = struct('th2', th2(:), 'A', A, 'B', B, 'D', D, 'E', E, 'G', G, 'T', T, ...
           'O2', O2, 'O4', O4, 'th4', rad2deg(psi4) - 90, 'beta', rad2deg(beta), 'mu', mu);
end
