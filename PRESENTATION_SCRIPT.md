# Presentation Script: Part 1, Motion & Adaptability (Parthav)

Speaker script for Parthav's part of the CS 690K project "Design and Optimization of a Spring-Actuated Linkage Mechanism for a Robotic Gripper". Tilden presents part 2 (force and feasibility). The same text is in each slide's speaker notes.
About 940 words, roughly 7 minutes at a normal speaking pace.


## Slide 1: Title (Parthav & Tilden)

Hi, I’m Parthav. Tilden and I worked on the design and optimization of a spring-actuated linkage mechanism for a robotic gripper, inspired by the AgiBot OmniPicker. The finger uses a spring to switch between two linkage setups when it touches an object, so it can wrap around things instead of just pinching them.

I’ll cover part one, motion and adaptability. Tilden will cover part two, forces and feasibility.

The question for my part is simple: when does the finger wrap an object, and when does it only pinch it? Wrapping is better, because the object is held at two points per finger and can’t slip out. That depends almost entirely on the link lengths, so I built a kinematic model in MATLAB, checked it against a separate Python version, and used it to compare designs.

## Slide 2: One motor, two four-bars

Here’s how the finger works, shown for our best design, C1.

On the left is config 1. Before anything is touched, the spring link acts like a solid bar, so the motor drives one four-bar and the whole finger swings closed as a single piece.

In the middle, the first finger segment touches the object and gets stopped. If the object pushes hard enough, the spring gives way. That’s the switch.

On the right is config 2. With the first segment held still, a second four-bar takes over and curls the fingertip segment around the object until it touches too. Now the object is held at two points per finger.

## Slide 3: Eight link lengths

These are the eight link lengths I could change.

a is the crank, the link the motor turns. b is the coupler, which is the spring link. c is the rocker arm, meaning where the coupler grabs the finger, measured from the finger’s base pivot. d is the fixed gap between the two pivots in the palm.

Lp and Ld are the two finger segments: proximal is the first one, distal is the fingertip. h is link 6, which drives the fingertip segment, and g is the small lever on the fingertip segment that link 6 pushes on.

Every other label in the code is defined in PARAMETERS.md in our repo.

## Slide 4: The switch is a force balance

When does the switch actually happen? It’s a balance of moments about the finger’s base pivot.

The object pushes on the finger pad with force F, at a distance s from the pivot. The spring holds back with its preload P, acting through the rocker arm c and the transmission angle mu. The finger switches once F times s is bigger than P times c times sine mu.

Rearranging gives rho, the switch-force ratio: how hard the object has to push compared with the spring preload. Too small and it switches at the slightest touch; too big and it never switches. We treat 0.3 to 3 as the reliable window, and about 99 percent of switched grasps in every design land inside it.

The key point: rho is set mostly by c and by where the object touches, not by the crank angle.

## Slide 5: Wrapping lives in one height band

To compare designs fairly, I tested each one against the same 594 objects: circles from 15 to 100 millimetres across, placed at heights from 25 to 105 millimetres above the palm.

Object size goes across, height goes up. Dark blue is what we want, an enclosing wrap, where the contacts sit on both sides of the object’s middle so it’s trapped. The share of dark blue is our main score, wrap area.

The pattern is the same for every design. Wrapping only happens in a band of heights just below the finger’s knuckle. Above that band the fingertip touches first and you only get a pinch. Below it the finger switches but the tip never reaches the object.

Comparing the baseline on the left with C1 in the middle, the optimized design makes that dark blue band much bigger.

## Slide 6: Tuning triples the wrap area

Here’s the headline. Next to the baseline, B0, I optimized for four different goals. Just by choosing better link lengths, the enclosing wrap area goes from 6 percent to 19 percent, roughly three times more, and depth tolerance goes from 14 millimetres to 41. The winners, C1 and C3, use a longer first segment, a shorter fingertip segment, and a longer rocker arm, around 49 millimetres.

The other candidates trade differently. C2 covers the widest range of sizes and is the only one that wraps a 50 millimetre object, but it has the lowest transmission angle. C4 is best for big objects and has the most depth tolerance, but wraps only 11 percent of sizes.

The catch for C1 and C3 is the spring: they need about 25 millimetres of spring travel, which is a lot. So there’s no single winner. It depends on what you care about most.

## Slide 7: What I found, and what goes to Tilden

To wrap up my part, four findings. One: wrapping only happens in a height band just below the knuckle. Two: better link lengths triple both the wrap area and the depth tolerance. Three: small objects, under about 50 millimetres, are hard for every design, because the finger can’t close in far enough. Four: the coupler b is the most sensitive link. Shorten it by 15 percent and wrapping disappears, so it needs to be made precisely. The fingertip lever g and the fingertip segment Ld barely matter.

My model has limits: round objects only, and no friction or collision checks.

What I pass on to the force half is on the right: how much spring travel each design needs, which designs compress versus stretch the spring, and rho, which turns the spring preload into the contact force needed to switch. With that, I’ll hand over to Tilden for forces and feasibility.
