function [dist, Q, s] = seg_dist(C, P0, P1)
% Distance from point C (1x2) to segments P0-P1 (Nx2 or 1x2 each); Q = closest point.
d  = P1 - P0;
L2 = sum(d.^2, 2);
s  = sum((C - P0) .* d, 2) ./ L2;
s  = min(max(s, 0), 1);
Q  = P0 + s .* d;
dist = sqrt(sum((C - Q).^2, 2));
end
