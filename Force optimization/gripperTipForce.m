
function [Ftip, P, Jtip, joints, uF] = gripperTipForce( ...
    L1, L2, L3, L4, L5, Lf, theta, beta, torque, forceAngle)

% Calculate fingertip force for a four-bar robotic gripper.
%
% Inputs:
%   L1         - Length AB (mm)
%   L2         - Length BC (mm)
%   L3         - Length CD (mm)
%   L4         - Length DE (mm)
%   L5         - Length AE (mm)
%   Lf         - Finger length (mm)
%   theta      - Input link angle (deg)
%   beta       - Interior angle ABC (deg)
%   torque     - Motor stall torque magnitude (N*m)
%   forceAngle - Fingertip force direction (deg), default 0
%
% Outputs:
%   Ftip       - Fingertip force magnitude (N)
%   P          - Fingertip position [x; y] (mm)
%   Jtip       - Fingertip Jacobian (m/rad)
%   joints     - Positions of A, C, D, E, P (mm)
%   uF         - Angle of fingertip force

    % Convert link dimensions to m
    L1 = L1 / 1000;
    L2 = L2 / 1000;
    L3 = L3 / 1000;
    L4 = L4 / 1000;
    L5 = L5 / 1000;
    Lf = Lf / 1000;

    % Initialize outputs for infeasible configurations
    Ftip = NaN;
    P = NaN(2,1);
    Jtip = NaN(2,1);
    joints = NaN(2,6);
    uF = NaN(2,1);

    % 90-degree counterclockwise rotation matrix
    R90 = [0 -1;
           1  0];

    %% 1. Calculate effective link AC

    % Law of cosines
    AC = sqrt(L1^2 + L2^2 - 2*L1*L2*cosd(beta));

    % Output AC in mm
    LAC = AC * 1000;

    % Angular offset between AB and AC
    gamma = atan2d(L2*sind(beta), ...
        L1 - L2*cosd(beta));

    % Orientation of effective link AC
    thetaAC = theta - gamma;

    %% 2. Calculate positions of A, C and E

    A = [0; 0];

    E = [0; L5];

    B = L1 * [cosd(theta);
              sind(theta)];

    C = AC * [cosd(thetaAC);
              sind(thetaAC)];

    %% 3. Calculate position of D

    % Vector from C to E
    CE = E - C;
    d = norm(CE);

    % Check whether the linkage can be assembled
    
    if d > L3 + L4 || d < abs(L3 - L4) || d < 1e-12
        fprintf('Invalid configuration\n')
        return
    end 
    

    % Unit vector from C to E
    uCE = CE / d;

    % Circle intersection geometry
    a = (L3^2 - L4^2 + d^2) / (2*d);

    h = sqrt(max(0, L3^2 - a^2));

    % Select assembly configuration
    %D = C + a*uCE + branch*h*R90*uCE;
    D = C + a*uCE + h*R90*uCE;

    %% 4. Calculate fingertip position

    uCD = (D - C) / L3;

    P = D + Lf*R90*uCD;

    % Store joint positions in mm
    joints = 1000 * [A, B, C, D, E, P];

    P = P * 1000;

    %% 5. Calculate analytical Jacobian

    % Derivative of C with respect to theta (radians)
    dC = R90 * (C - A);

    % Unit vector from E to D
    uED = (D - E) / L4;

    % Differentiated linkage constraints
    M = [uCD';
         uED'];

    b = [dot(uCD, dC);
         0];

    % Check for linkage singularity
    
    if rcond(M) < 1e-10
        fprintf('Singular configuration\n')
        return
    end
    
    % Derivative of D with respect to theta
    dD = M \ b;

    % Derivative of fingertip position
    Jtip = dD + (Lf/L3)*R90*(dD - dC);

    %% 6. Calculate fingertip force

    % Unit vector in the direction of the gripping force
    if nargin < 10
        uF = uCD;
    else
        uF = [cosd(forceAngle);
              sind(forceAngle)];
    end

    % Jacobian projected onto force direction
    Jforce = dot(Jtip, uF);

    % Check for force transmission singularity
    if abs(Jforce) < 1e-9
        return
    end

    % Virtual work relationship
    Ftip = abs(torque / Jforce);
    
end
