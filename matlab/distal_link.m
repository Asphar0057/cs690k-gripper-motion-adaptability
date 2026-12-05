function [G, psi5, T] = distal_link(P, E, D, sgnG)
% Link 6 (E-G, length h) and distal link (D-G offset, length g) -> fingertip T.
G    = circ_int(E, P.h, D, P.g, sgnG);
psi5 = atan2(G(:,2) - D(:,2), G(:,1) - D(:,1)) - deg2rad(P.zeta);
T    = D + P.Ld * [cos(psi5), sin(psi5)];
end
