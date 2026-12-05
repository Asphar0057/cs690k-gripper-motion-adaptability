function X = circ_int(p0, r0, p1, r1, sgn)
% Intersection of circle(p0,r0) and circle(p1,r1). p0, p1: Nx2 or 1x2 (implicit expansion).
% Returns NaN rows where the circles do not intersect.
dv  = p1 - p0;
dd  = sqrt(sum(dv.^2, 2));
aa  = (r0^2 - r1^2 + dd.^2) ./ (2*dd);
hh2 = r0^2 - aa.^2;
hh  = sqrt(max(hh2, 0));
hh(hh2 < 0) = NaN;
ux  = dv ./ dd;
pm  = p0 + aa .* ux;
pp  = [-ux(:,2), ux(:,1)];
X   = pm + sgn * hh .* pp;
end
