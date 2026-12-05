
clear; clc; close all;

%% 1. Define fixed parameters

Ltotal = 158.5;      % Total link length (mm)
Lf = 48;             % Finger length (mm)
beta = 114;          % Interior angle ABC (deg)
torque = 3.5;        % Motor stall torque (N*m)

% Operating range
thetaRange = 110:1:160;

% Objective type: 'average', 'minimum', or 'maximum'
objectiveType = 'minimum';

% Minimum allowed projected Jacobian (m/rad)
% Prevents optimization toward force singularities
Jmin = 0.005;

%% 2. Initial link lengths

%                AB  BC  CD  DE    AE
L0 =            [47, 31, 12, 43.5, 25];

% Scale initial design to satisfy total length
k = Ltotal / sum(L0);
L0 = L0 * k;
Lf = Lf * k;

Jmin = k * Jmin;

%% 3. Define constraints

% Lower bounds for each link (mm)
lb = k * [15, 10, 5, 15, 10];

% Upper bounds for each link (mm)
ub = k * [70, 60, 35, 70, 60];

% Linear equality constraint
% L1 + L2 + L3 + L4 + L5 = Ltotal
Aeq = [1 1 1 1 1];
beq = Ltotal;

% No linear inequality constraints
A = [];
b = [];

%% 4. Define objective function

objective = @(L) gripperObjective( ...
    L, Lf, thetaRange, beta, torque, ...
    objectiveType, Jmin);

%% 5. Optimization settings

options = optimoptions('fmincon', ...
    'Algorithm', 'sqp', ...
    'Display', 'iter', ...
    'MaxIterations', 500, ...
    'MaxFunctionEvaluations', 10000, ...
    'StepTolerance', 1e-8, ...
    'OptimalityTolerance', 1e-6);

%% 6. Run optimization

[Lopt, fval, exitflag] = fmincon( ...
    objective, L0, A, b, Aeq, beq, ...
    lb, ub, [], options);

%% 7. Display results

fprintf('\nOptimized link lengths:\n');

linkNames = {'AB','BC','CD','DE','AE'};

for i = 1:5
    fprintf('%s = %.3f mm\n', ...
        linkNames{i}, Lopt(i));
end

fprintf('\nTotal length = %.3f mm\n', sum(Lopt));

if fval >= 0
    warning('No valid optimized design was found.');
else
    fprintf('Optimized objective force = %.3f N\n', -fval);
end

fprintf('Exit flag = %d\n', exitflag);


%% 8. Compare original and optimized designs

thetaPlot = min(thetaRange):0.1:max(thetaRange);

N = length(thetaPlot);

F_original = NaN(1,N);
F_optimized = NaN(1,N);

P_original = NaN(2,N);
P_optimized = NaN(2,N);

for i = 1:N

    % Original design
    [F_original(i), P_original(:,i)] = ...
        gripperTipForce( ...
        L0(1), L0(2), L0(3), L0(4), L0(5), Lf, ...
        thetaPlot(i), beta, torque);

    % Optimized design
    [F_optimized(i), P_optimized(:,i)] = ...
        gripperTipForce( ...
        Lopt(1), Lopt(2), Lopt(3), Lopt(4), Lopt(5), Lf, ...
        thetaPlot(i), beta, torque);

end

% Plot force vs motor angle

figure;
hold on;
grid on;

plot(thetaPlot, F_original, ...
    'b-', 'LineWidth', 2, ...
    'DisplayName', 'Original design');

plot(thetaPlot, F_optimized, ...
    'r-', 'LineWidth', 2, ...
    'DisplayName', 'Optimized design');

xlabel('Motor angle (deg)');
ylabel('Fingertip force (N)');
title('Gripping Force Comparison');

legend('Location','best');

% Plot fingertip trajectories

figure;
hold on;
grid on;
axis equal;

plot(P_original(1,:), P_original(2,:), ...
    'b-', 'LineWidth', 2, ...
    'DisplayName', 'Original design');

plot(P_optimized(1,:), P_optimized(2,:), ...
    'r-', 'LineWidth', 2, ...
    'DisplayName', 'Optimized design');

xlabel('x (mm)');
ylabel('y (mm)');
title('Fingertip Trajectory Comparison');

legend('Location','best');

% Compare performance metrics

Favg_original = mean(F_original);
Favg_optimized = mean(F_optimized);

Fmin_original = min(F_original);
Fmin_optimized = min(F_optimized);

Fmax_original = max(F_original);
Fmax_optimized = max(F_optimized);

improvement = 100 * ...
    (Favg_optimized - Favg_original) / Favg_original;

fprintf('\nPerformance comparison:\n');

fprintf('Original average force: %.2f N\n', Favg_original);
fprintf('Optimized average force: %.2f N\n', Favg_optimized);

fprintf('Original minimum force: %.2f N\n', Fmin_original);
fprintf('Optimized minimum force: %.2f N\n', Fmin_optimized);

fprintf('Original maximum force: %.2f N\n', Fmax_original);
fprintf('Optimized maximum force: %.2f N\n', Fmax_optimized);

fprintf('Average force improvement: %.2f %%\n', improvement);

