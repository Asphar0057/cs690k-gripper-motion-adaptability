# Presentation Script: Motion & Adaptability

Speaker script for my part of the CS 690K project, one section per slide. The same text is in each slide's speaker notes. About 1,360 words, roughly 10 minutes at a normal speaking pace.

## Slide 1: Title

Hi everyone, I’m Tilden. Our project is a robotic gripper finger inspired by the AgiBot OmniPicker. The finger uses a spring to switch between two linkage setups when it touches an object, so it can wrap around things instead of just pinching them.

We split the project into two halves. I did the motion and adaptability half: how the linkage moves, and which link lengths let it grip the widest range of objects. The force and spring-sizing half is the other part of the project.

## Slide 2: The question

The question I set out to answer is simple. When the gripper closes on an object, does the finger wrap around it, or does it only pinch it with the tip?

Wrapping is better, because the object is held at two points per finger and physically can’t slip out. Whether that happens depends almost entirely on the link lengths, so that’s what I studied. I built a kinematic model of the linkage in MATLAB, checked every number against a separate Python version, and then used it to test and compare different designs.

## Slide 3: One motor, two four-bars

Here’s how the finger works, shown for our best design, C1.

On the left is config 1. Before anything is touched, the spring link acts like a solid bar, so the motor drives one four-bar and the whole finger swings closed as a single piece.

In the middle, the first finger segment touches the object and gets stopped. If the object pushes hard enough, the spring gives way. That’s the switch.

On the right is config 2. With the first segment held still, a second four-bar takes over and curls the fingertip segment, shown in orange, around the object until it touches too. Now the object is held at two points per finger.

## Slide 4: Eight link lengths

These are the eight link lengths I could change.

a is the crank, the link the motor turns. b is the coupler, which is the spring link. c is the rocker arm, meaning where the coupler grabs the finger, measured from the finger’s base pivot. d is the fixed gap between the two pivots in the palm.

Lp and Ld are the two finger segments: proximal is the first one, distal is the fingertip. h is link 6, which drives the fingertip segment, and g is the small lever on the fingertip segment that link 6 pushes on.

Every other label and output in the code is defined in PARAMETERS.md in our repo.

## Slide 5: The switch is a force balance

When does the switch actually happen? It’s a balance of moments about the finger’s base pivot.

The object pushes on the finger pad with force F, at a distance s from the pivot. The spring holds back with its preload P, acting through the rocker arm c and the transmission angle mu. The finger switches once F times s is bigger than P times c times sine mu.

Rearranging gives rho, the switch-force ratio. It says how hard the object has to push compared with the spring preload. If rho is too small, the finger switches at the slightest touch. If it’s too big, it never switches. We treat 0.3 to 3 as the reliable window.

The plot shows rho drops as the contact point moves further out along the finger. About 99 percent of switched grasps in every design land inside the window. The key point: rho is set mostly by c and by where the object touches, not by the crank angle.

## Slide 6: What the fingertip does

This shows the motion itself, for design C1.

On the left, the blue arc is the fingertip path while the finger closes freely. Each orange curve starts at a different switch point and shows the fingertip curling inward after the switch. That curling is what lets the finger wrap around an object.

On the right are the joint angles over the stroke. The green line is the transmission angle mu. It stays between about 80 and 88 degrees, well above the 35 degree limit. That means the linkage pushes efficiently and never comes close to jamming.

## Slide 7: 594 objects per design

To compare designs fairly, I tested every design against the same set of objects: circles from 15 to 100 millimetres across, placed at heights from 25 to 105 millimetres above the palm. That’s 18 sizes times 33 heights, so 594 test objects per design.

Each test ends in one of these six outcomes. The one we want is the last one, the enclosing wrap. There the two contact points sit on opposite sides of the object’s middle, so it physically can’t slip out.

The main score I use, wrap area, is simply the share of the 594 tests that end in an enclosing wrap.

## Slide 8: Wrapping lives in one height band

Here are those outcomes as maps. Object size goes across, height goes up, and dark blue is an enclosing wrap.

The pattern is the same for every design. Wrapping only happens in a band of heights just below the finger’s knuckle. Above that band, in orange, the fingertip touches first and you only get a pinch. Below it, in light blue, the finger switches but the tip never reaches the object.

Comparing the baseline on the left with C1 in the middle, you can see the optimized design makes that dark blue band much bigger.

## Slide 9: 6% → 19%

That’s the headline result. Just by choosing better link lengths, the enclosing wrap area goes from 6 percent of the test grid to 19 percent, roughly three times more.

Depth tolerance, meaning how far up or down the object can sit and still get wrapped, goes from 14 millimetres to 41.

The winning designs share a pattern: a longer first segment, a shorter fingertip segment, and a longer rocker arm c, around 49 millimetres.

## Slide 10: Five designs, five trade-offs

I optimized for four different goals, which gave four candidates next to the baseline, B0.

C1 maximizes wrap area. C2 covers the widest range of sizes and is the only one that wraps a 50 millimetre object, but it pays for that with the lowest transmission angle. C3 targets reliable switching and ends up very close to C1. C4 is best for big objects and has the most depth tolerance, but it only wraps 11 percent of the sizes.

The catch for C1 and C3 is the spring: they need about 25 millimetres of spring travel, which is a lot. So there’s no single winner. It depends on what you care about most.

## Slide 11: The coupler is the touchiest link

Finally, how sensitive is the design to manufacturing errors? I changed one link at a time by plus or minus 10 percent on the baseline.

The coupler b is the most sensitive. Shorten it by 15 percent and wrapping disappears completely. Link 6, h, is next: making it 10 percent longer costs about 4 points of wrap area. The fingertip lever g and the fingertip segment Ld barely matter, under 1.5 points.

On the right, the transmission angle drops the most when h is shortened. So b and h are the links to make most precisely.

## Slide 12: What I found

To sum up, four main findings.

One: wrapping happens in one height band, just below the knuckle.

Two: tuning the link lengths triples both the wrap area and the depth tolerance.

Three: small objects, under about 50 millimetres, are hard for every design, because the finger can’t close in far enough.

Four: whether the finger switches is mainly decided by the rocker arm length c and by where the object touches. So that’s the knob to tune.

## Slide 13: Limits and hand-off

A few honest limits. I only tested round objects, so flat or boxy objects will mostly get pinched. The model has no friction and doesn’t check whether links physically collide. The layout of the switch is my best reading of how the OmniPicker works. And wrap area is a score for comparing designs, not an absolute number.

On the right is what I hand over to the force half of the project: how much spring travel each design needs; the fact that C2 and C4 stretch the spring, so they need an extension spring instead of a compression spring; and rho, which turns the spring preload into the contact force needed to switch.

## Slide 14: Thank you / questions

Thanks for listening. All the code, the data and the figures are on GitHub, and the MATLAB model runs in both MATLAB and Octave. Happy to take questions.
