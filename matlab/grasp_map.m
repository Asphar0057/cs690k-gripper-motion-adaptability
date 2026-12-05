function [M, th2, S] = grasp_map(P, Ds, Ys)
[th2, S] = free_travel(P);
nY = numel(Ys); nD = numel(Ds);
M = struct('cat', nan(nY,nD), 'rho', nan(nY,nD), 'spread', nan(nY,nD), 'enclose', nan(nY,nD), 'dl', nan(nY,nD));
for i = 1:nY
    for j = 1:nD
        r = grasp(P, th2, S, Ds(j), Ys(i));
        M.cat(i,j) = r.cat;  M.rho(i,j) = r.rho;  M.spread(i,j) = r.spread;
        M.enclose(i,j) = r.enclose;  M.dl(i,j) = r.dl;
    end
end
end
