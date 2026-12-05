function S = config2(P, Bc, Dc, th2, Gref)
% CONFIG 2 (after the proximal link is stopped): B and D are frozen, the coupler spring yields,
% and the loop B-E-G-D (ground = stopped proximal link) drives the distal link.
th = th2(:) * pi/180;
[O2, O4] = base_points(P);
A  = O2 + P.a * [cos(th), sin(th)];
v  = A - Bc;
s  = v ./ sqrt(sum(v.^2, 2));
sp = [-s(:,2), s(:,1)];
E  = Bc + (P.b - P.e) * s - P.ep * sp;
sg = P.sgnG;
if nargin >= 5                      % keep the branch that matches config 1 at the switch
    g1 = circ_int(E(1,:), P.h, Dc, P.g,  1);
    g2 = circ_int(E(1,:), P.h, Dc, P.g, -1);
    if norm(g1 - Gref) <= norm(g2 - Gref), sg = 1; else, sg = -1; end
end
[G, psi5, T] = distal_link(P, E, Dc, sg);
dl   = sqrt(sum((A - Bc).^2, 2)) - P.b;     % spring length change (mm)
d4   = Dc - O4;  psi4 = atan2(d4(2), d4(1));
rel  = psi5 - psi4; beta = nan(size(rel)); ok = ~isnan(rel); beta(ok) = unwrap(rel(ok));
D    = repmat(Dc, numel(th), 1);  B = repmat(Bc, numel(th), 1);
S = struct('th2', th2(:), 'A', A, 'E', E, 'G', G, 'T', T, 'D', D, 'B', B, 'dl', dl, ...
           'beta', rad2deg(beta), 'O2', O2, 'O4', O4);
end
