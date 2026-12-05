function [th2, S] = free_travel(P, n)
% Usable closing stroke of config 1: assembled and fingertip short of the centerline.
if nargin < 2, n = 441; end
th2all = P.th2_open + linspace(0, P.span, n)';
S  = config1(P, th2all);
ok = ~(any(isnan(S.B), 2) | any(isnan(S.T), 2)) & (S.T(:,1) > P.t);
bad = find(~ok, 1, 'first');
if isempty(bad), k = n; else, k = bad - 1; end
th2 = th2all(1:k);
fn = fieldnames(S);
for i = 1:numel(fn)
    v = S.(fn{i});
    if size(v,1) == n, S.(fn{i}) = v(1:k, :); end
end
end
