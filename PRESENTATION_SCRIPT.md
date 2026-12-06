# Presentation Script: Motion & Adaptability (Parthav)

Speaker script for Parthav's slides in the CS 690K project "Design and Optimization of a Spring-Actuated Linkage Mechanism for a Robotic Gripper" (Parthav & Tilden). Tilden presents the force and spring half next. The same text is in each slide's speaker notes.

About 950 words, roughly 7 minutes at a normal speaking pace.

## Slide 1: Design and Optimization of a Spring-Actuated Linkage Mechanism for a Robotic Gripper.

Hi, I’m Parthav. Tilden and I worked on the design and optimization of a spring-actuated linkage mechanism for a robotic gripper, inspired by the AgiBot OmniPicker.

I’ll start with how the finger moves and which shapes grip best. Then Tilden will take over with the forces and the spring.

## Slide 2: A pinch can slip. A wrap holds.

Let’s start with the problem. Most simple grippers just pinch: two fingertips squeeze the object from the sides. That’s quick, but if the object is round or heavy, it can slide right out.

A better grip is a wrap, where the finger curls around the object and touches it in two places. Then the object is trapped.

Our gripper can do both with only one motor. The trick is a spring inside the linkage. My question was: for which finger shapes does it actually wrap, and for which does it end up just pinching?

## Slide 3: One motor. A spring decides when to curl.

Here’s how it works, step by step. This is one of our designs closing on an 85 millimetre object.

Step one: the gripper closes. The spring is stiff enough to act like a solid bar, so the whole finger swings in as one piece. In engineering terms this is one four-bar linkage.

Step two: the lower part of the finger hits the object and gets stopped. If the object pushes back hard enough, the spring gives way. We call that the switch.

Step three: the motor keeps turning, but now the lower finger is held still, so a second four-bar takes over and curls the fingertip around the object until it touches too. Now it’s a wrap.

## Slide 4: Eight lengths decide everything.

So what controls whether it wraps or pinches? The lengths of the links.

The finger is a chain of eight links. a is the crank the motor turns. b is the coupler, which is the spring link. c is the rocker arm, where the coupler grabs the finger. d is the fixed gap between the two pivots in the palm. Lp and Ld are the two finger segments, the lower finger and the fingertip. h is link 6, which pushes the fingertip, and g is the small lever it pushes on.

Change any one of these and the finger moves differently. My job was to find the combination that wraps the most objects. Every label is also explained in PARAMETERS.md in our repo.

## Slide 5: The object has to push past the spring.

But when exactly does the switch happen? It’s like a see-saw around the finger’s base pivot.

On one side, the object pushes with force F, at a distance s from the pivot. On the other side, the spring holds back with strength P, through the rocker arm c at angle mu. The finger switches once the object’s side wins.

If we rearrange that, we get one number, rho: how hard the object has to push compared with the spring. Too small and the finger switches at the lightest touch. Too big and it never switches. Between 0.3 and 3 works well, and about 99 percent of switches in all our designs land there.

The plot shows the key point: rho depends mostly on c and on where the object touches, not on how far the motor has turned.

## Slide 6: We tested 594 virtual objects.

To compare designs fairly, I put each one through the same test: 594 virtual round objects, from 15 to 100 millimetres wide, placed at every height above the palm.

Each little square is one test. Object size goes across, height goes up. Dark blue means a secure wrap, where the finger touches both sides of the object’s middle so it’s trapped.

And here’s the surprise: wrapping only happens in one narrow band, just below the finger’s knuckle. If the object sits higher, the fingertip hits it first and you just get a pinch. If it sits lower, the finger switches but the tip never reaches it.

The original design on the left wraps only 6 percent of the objects. So the question became: can better lengths make that band bigger?

## Slide 7: 6% → 19%

Yes, it can. I let an optimizer search over the eight lengths, and the best design wraps 19 percent of the test objects instead of 6. That’s three times as many, without adding a single part, just by changing lengths.

It’s also much more forgiving. The object can sit anywhere within a 41 millimetre range of heights and still get wrapped, up from 14 millimetres.

The winning shape has a longer lower finger, a shorter fingertip, and a longer rocker arm, around 49 millimetres.

## Slide 8: No single design wins everything.

I actually optimized for four different goals, which gave four designs next to the original, B0.

C1 and C3 wrap the most objects, but they need about 25 millimetres of spring travel, which is a lot. C2 handles the widest range of sizes and is the only one that wraps a 50 millimetre object, but its links are at a poorer angle, so it pushes less efficiently. C4 is the most forgiving about height, but only wraps big objects.

So there’s no single winner. The right pick depends on what the gripper needs to hold, and on whether the spring Tilden designs can give that much travel.

## Slide 9: What we learned.

So, what did we learn from the motion side?

One: wraps need the right height. The object has to sit just below the knuckle.

Two: small objects are hard. No design wraps anything under 50 millimetres, because the finger simply can’t close in far enough.

Three: the spring link has to be made precisely. If coupler b is 15 percent too short, wrapping disappears completely, while the fingertip lengths barely matter.

And four: our best designs need up to 25 millimetres of spring travel, and some stretch the spring instead of compressing it. Whether a real spring can do that is a force question, and that’s where Tilden takes over.
