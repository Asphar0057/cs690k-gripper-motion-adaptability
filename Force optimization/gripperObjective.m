
function cost = gripperObjective( ...
    L, Lf, thetaRange, beta, torque, ...
    objectiveType, Jmin)

% Extract individual link lengths
L1 = L(1);
L2 = L(2);
L3 = L(3);
L4 = L(4);
L5 = L(5);

% Penalty for invalid designs
penalty = 1e6;

N = length(thetaRange);

F = NaN(1,N);
Jforce = NaN(1,N);

%% Evaluate force over operating range

for i = 1:N

    [F(i), ~, Jtip, ~, uF] = ...
        gripperTipForce( ...
        L1, L2, L3, L4, L5, Lf, ...
        thetaRange(i), beta, torque);

    % Reject invalid or singular configurations
    if ~isfinite(F(i)) || ...
            any(~isfinite(Jtip)) || ...
            any(~isfinite(uF))

        cost = penalty;
        return

    end

    % Project Jacobian onto force direction
    Jforce(i) = dot(Jtip, uF);

    % Reject configurations near force singularity
    if abs(Jforce(i)) < Jmin

        cost = penalty;
        return

    end

end

% Reject force direction reversals within operating range
if min(Jforce) < 0 && max(Jforce) > 0
    cost = penalty;
    return
end

%% Calculate objective

switch objectiveType

    case 'average'
        cost = -mean(F);

    case 'minimum'
        cost = -min(F);

    case 'maximum'
        cost = -max(F);

    otherwise
        error('Invalid objective type.');

end

end
