# Project Proposal: Design and Optimization of a Spring-Actuated Linkage Mechanism for a Robotic Gripper

*Inspired by the AgiBot OmniPicker. Robot Dynamics course project.*

## Overview
This project investigates the design and optimization of a spring-actuated linkage mechanism for a robotic gripper, inspired by the AgiBot OmniPicker. The mechanism uses a spring to essentially switch between two different 4-bar linkage configurations on contact with an object, allowing the gripper fingers to adapt to the object's shape and achieve a secure grasp. The objective is to determine how linkage geometry influences the gripper's range of motion, gripping force, and ability to accommodate objects of different sizes.

## Approach
The project involves a kinematic model of the linkage to analyze fingertip trajectories and identify the conditions required for switching between configurations. MATLAB simulations will be used to investigate the effects of varying link lengths on the mechanism's behavior. A CAD model could also be developed in SolidWorks to visualize the motion and validate the analytical results.

## Expected challenges
- Coding the kinematic model of the linkages.
- Balancing gripping force against finger travel and mechanical constraints.
- Avoiding unintended switching or unstable configurations during grasping.

## Evaluation
Candidate designs will be compared using defined performance metrics, to identify linkage geometries that improve adaptability and gripping performance while maintaining a mechanically feasible design.

## Work split (two parts, developed independently and combined at the end)
- **Motion and adaptability** (completed, see `RESULTS_motion_adaptability.md`): kinematic model of both configurations, switching conditions, fingertip trajectories, object-size adaptability, link-length sweeps, candidate comparison.
- **Force and feasibility** (separate part): spring and statics model, grip force versus finger travel and object size, spring sizing and mechanical constraints, SolidWorks validation.

Author: Tilden
