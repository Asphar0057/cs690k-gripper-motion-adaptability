% RUN_MOTION_ADAPTABILITY  Motion & adaptability study of the spring-switched linkage finger.
%   Computes, for every candidate geometry: free-closing kinematics (config 1), the switching
%   condition, post-contact kinematics (config 2) and an object size x height adaptability map.
%   Then runs +/-20% one-at-a-time link-length sweeps on the baseline.
%   Outputs: figures in ./out and candidate_metrics.csv. Units mm / deg.
clear; close all; clc;
if ~exist('out','dir'), mkdir out; end
C  = candidates();
Ds = 15:5:100;            % object diameters (mm)
Ys = 25:2.5:105;          % object centre heights above the palm (mm)

%% 1) Metrics for every candidate
rows = [];  maps = cell(numel(C),1);  trav = cell(numel(C),1);
for i = 1:numel(C)
    P = C(i);
    [M, th2, S] = grasp_map(P, Ds, Ys);
    s = summarize_map(P, M, th2, S, Ds, Ys);
    maps{i} = M;  trav{i} = {th2, S};
    rows = [rows; s]; %#ok<AGROW>
    fprintf('%-20s enclose %5.1f%%  size cover %5.1f%%  depth window %5.1f mm  mu_min %5.1f  rho_med %4.2f  spring %4.1f mm\n', ...
        P.name, 100*s.frac_enclose, 100*s.size_cover, s.depth_window, s.mu_min, s.rho_med, s.spring_stroke);
end
% plain CSV writer (no table class) so the script also runs in GNU Octave
fn  = fieldnames(rows);
fid = fopen('candidate_metrics.csv', 'w');
fprintf(fid, 'name%s\n', sprintf(',%s', fn{:}));
for i = 1:numel(rows)
    v = cellfun(@(f) rows(i).(f), fn);
    fprintf(fid, '%s%s\n', C(i).name, sprintf(',%.6g', v));
end
fclose(fid);

%% 2) Kinematics of config 1 and config 2 (design C1)
P = C(2);  th2 = trav{2}{1};  S = trav{2}{2};
figure('Position',[100 100 1100 480]);
subplot(1,2,1); hold on; axis equal; grid on;
plot(S.T(:,1), S.T(:,2), 'b', 'LineWidth', 2.5);
for kk = round(linspace(8, numel(th2)-8, 6))
    th2b = linspace(th2(kk), th2(end), 120)';
    S2 = config2(P, S.B(kk,:), S.D(kk,:), th2b, S.G(kk,:));
    ok = ~any(isnan(S2.T),2) & (S2.T(:,1) > P.t);  m = find(~ok,1,'first'); if isempty(m), m = numel(ok)+1; end
    plot(S2.T(1:m-1,1), S2.T(1:m-1,2), 'Color', [0.96 0.45 0.19], 'LineWidth', 1.3);
    plot(S.T(kk,1), S.T(kk,2), 'bo', 'MarkerFaceColor', 'b');
end
xlabel('x (mm)'); ylabel('y (mm)'); title({'Fingertip paths', 'config 1 (blue)', 'config 2 after switching (orange)'}, 'FontSize', 9);
subplot(1,2,2); hold on; grid on;
plot(th2, S.th4, 'LineWidth', 2); plot(th2, S.beta, 'LineWidth', 2); plot(th2, S.mu, 'LineWidth', 2);
yline(35, ':'); xlabel('Crank angle \theta_2 (deg)'); ylabel('Angle (deg)');
title({'Config 1 joint angles', '\theta_4 proximal (blue), \beta distal (orange)', '\mu transmission (yellow), dotted = 35 deg limit'}, 'FontSize', 9);
saveas(gcf, 'out/kinematics_C1.png');

%% 3) Adaptability maps
figure('Position',[100 100 1300 420]);
for k = 1:3
    subplot(1,3,k);
    cat = maps{k}.cat;  code = cat;  code(cat==4 & maps{k}.enclose==1) = 5;
    imagesc(Ds, Ys, code); set(gca,'YDir','normal'); caxis([0 5]);
    colormap([0.9 0.9 0.9; 0.74 0.74 0.74; 0.96 0.45 0.19; 0.74 0.85 0.97; 0.49 0.70 0.93; 0.15 0.49 0.88]);
    title({C(k).name, sprintf('enclosing wrap %.0f%%', 100*rows(k).frac_enclose)});
    xlabel('Object diameter (mm)'); ylabel('Object centre height (mm)');
end
colorbar('Position',[0.93 0.2 0.012 0.6]);  % 0 too large, 1 none, 2 pinch only, 3 switched, 4 wrap, 5 enclosing wrap
saveas(gcf, 'out/adaptability_maps.png');

%% 4) One-at-a-time link sweeps on the baseline (+/-20%)
links  = {'a','b','c','d','h','g','Lp','Ld'};
scales = 0.80:0.05:1.20;
enc = nan(numel(scales), numel(links));  mu = nan(numel(scales), numel(links));
for L = 1:numel(links)
    for q = 1:numel(scales)
        Pq = C(1);  Pq.(links{L}) = C(1).(links{L}) * scales(q);  Pq.e = min(Pq.e, Pq.b - 5);
        [thq, Sq] = free_travel(Pq);
        if numel(thq) < 30, continue; end
        [Mq, thq, Sq] = grasp_map(Pq, Ds, Ys);
        sq = summarize_map(Pq, Mq, thq, Sq, Ds, Ys);
        enc(q,L) = 100*sq.frac_enclose;  mu(q,L) = sq.mu_min;
    end
end
figure('Position',[100 100 1400 650]);
for L = 1:numel(links)
    subplot(2,4,L); plot((scales-1)*100, enc(:,L), '-o', 'LineWidth', 1.8); grid on;
    title(links{L}); xlim([-20 20]); ylim([0 8]);
    if L > 4, xlabel('Length change (%)'); end
    if mod(L,4) == 1, ylabel('Enclosing wrap (%)'); end
end
saveas(gcf, 'out/link_sweeps.png');
fid = fopen('out/sweep_wrap_area.csv', 'w');
fprintf(fid, 'scale%s\n', sprintf(',%s', links{:}));
fprintf(fid, [repmat('%.6g,', 1, numel(links)) '%.6g\n'], [scales' enc]');
fclose(fid);
disp('Done. Figures and CSVs written to ./out and ./candidate_metrics.csv');
