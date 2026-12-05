function s = summarize_map(P, M, th2, S, Ds, Ys)
cat = M.cat;  dy = Ys(2) - Ys(1);
sw   = cat >= 3;  wrap = cat == 4;
enc  = wrap & (M.enclose == 1);
win  = sw & (M.rho >= 0.3) & (M.rho <= 3.0);
cols = any(enc, 1);
s.frac_enclose  = mean(enc(:));
s.frac_wrap     = mean(wrap(:));
s.frac_switch   = mean(sw(:));
s.frac_distal_first = mean(cat(:) == 2);
s.size_cover    = mean(cols);
if any(cols), s.depth_window = mean(sum(enc(:, cols), 1)) * dy; else, s.depth_window = 0; end
s.switch_window = sum(win(:)) / max(sum(sw(:)), 1);
s.rho_med       = median(M.rho(sw), 'omitnan');
s.mu_min = min(S.mu);  s.mu_max = max(S.mu);
s.th4_open = S.th4(1); s.th4_close = S.th4(end);
s.stroke_th2 = th2(end) - th2(1);
dl = M.dl(~isnan(M.dl));
if isempty(dl), s.spring_stroke = 0; else, s.spring_stroke = max(abs(dl)); end
end
