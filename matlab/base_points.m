function [O2, O4] = base_points(P)
O4 = [P.x4, 0];
O2 = O4 + P.d * [cosd(P.phid), sind(P.phid)];
end
