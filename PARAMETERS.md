# Parameter and Label Glossary

What every symbol, parameter, variable and output column in this project means. Units are **mm** for lengths and **degrees** for angles unless noted. The model is planar and covers **one finger** (the right one). The other finger is its mirror image about the centerline x = 0.

## 1. Points on the mechanism

| Label | What it is |
|---|---|
| **O4** | Finger base pivot, fixed to the palm at `(x4, 0)`. The proximal finger link rotates about it. |
| **O2** | Crank pivot, fixed to the palm. The motor drives the crank about this point. |
| **A** | Crank pin, at the end of the crank. Joins the crank to the coupler (spring link). |
| **B** | Where the coupler attaches to the proximal finger, at distance `c` from O4. |
| **D** | Proximal–distal joint (the finger's "knuckle"), at the end of the proximal link. |
| **E** | A point on the coupler where link 6 attaches. |
| **G** | Where link 6 attaches to the distal link, at distance `g` from D. |
| **T** | Fingertip, at the end of the distal link. |

## 2. Links

| Label | Name | Connects | Meaning |
|---|---|---|---|
| **a** | Crank | O2 → A | Driven input link. |
| **b** | Coupler / spring link | A → B | Spring-loaded link. Rigid before contact (config 1). Its length changes after the switch (config 2). |
| **c** | Rocker arm | O4 → B | Distance along the proximal finger from its base pivot to the coupler attachment. Main tuning knob for switching. |
| **d** | Ground link | O4 → O2 | Fixed distance between the two palm pivots. |
| **Lp** | Proximal link | O4 → D | Length of the first finger segment. |
| **Ld** | Distal link | D → T | Length of the second finger segment (knuckle to fingertip). |
| **h** | Link 6 | E → G | Drives the distal link from the coupler. |
| **g** | Distal pivot offset | D → G | Short lever on the distal link that link 6 pushes on. |

## 3. Geometry and setup parameters (`candidates.m`, `data/candidates.json`)

| Parameter | Meaning |
|---|---|
| `x4` | Horizontal distance of the finger base pivot O4 from the centerline (mm). Sets how wide the gripper opens. |
| `d` | Ground link length O4–O2 (mm). |
| `phid` | Direction of the ground link, the angle of the line from O4 to O2 measured from +x (deg). Places the crank pivot. |
| `a`, `b`, `c`, `Lp`, `Ld`, `h`, `g` | Link lengths (mm), see section 2. |
| `e` | Where E sits along the coupler: E is `e` mm from A, so `(b − e)` mm from B. |
| `ep` | Sideways offset of E from the coupler's centerline (mm). The sign picks the side. |
| `zeta` | Fixed angle between the lever D→G and the distal link's axis D→T (deg). A bend built into the distal part. |
| `th2_open` | Crank angle θ2 when the gripper is fully open (deg). |
| `span` | How far the crank may rotate from open (deg). The usable stroke ends earlier if the fingertip reaches the centerline. |
| `sgnB` | Assembly branch for point B (+1 or −1). A four-bar can be assembled two ways ("elbow up" or "elbow down"). This picks one. |
| `sgnG` | Assembly branch for point G (+1 or −1). Same idea for the link-6 loop. |
| `t` | Clearance / half pad thickness (mm). The fingertip must stay at x > t so it never crosses the mirror finger, and contact is detected when a link comes within `t` of the object surface. |
| `name` | Design label: **B0** baseline, **C1** max wrap area, **C2** wide size range, **C3** reliable switch, **C4** large object. |

## 4. Angles and motion variables

| Symbol | Code | Meaning |
|---|---|---|
| **θ2** | `th2` | Crank angle, the input (deg). |
| **θ4** | `th4` | Proximal finger angle from vertical (deg). Positive = tilted inward toward the object. |
| **β** | `beta` | Distal link angle relative to the proximal link (deg). How much the finger is "curled". |
| **μ** | `mu` | Transmission angle at B, between the coupler (B→A) and the finger (B→O4). Near 90° means good force transfer. Under about 35° the mechanism binds, so 35° is the design limit. |
| **ψ4, ψ5** | `psi4`, `psi5` | Absolute angles of the proximal and distal links from +x (internal, radians in code). |
| **Δl** | `dl` | Spring length change after the switch (mm). Negative = compressed, positive = extended. |

## 5. Switching condition

| Symbol | Meaning |
|---|---|
| **F_c** | Normal contact force from the object on the proximal finger pad. |
| **F_pre** | Spring preload, the force the spring link holds before it starts to yield. |
| **s** (`sc`) | Contact arm: distance from O4 along the proximal link to the contact point (mm). |
| **ρ** (`rho`) | Switch-force ratio `ρ = c·sin μ / s`. The finger switches when `F_c ≥ ρ·F_pre`. Small ρ means a light touch switches it. Large ρ means the object must push hard. The reliable window is **0.3 ≤ ρ ≤ 3**. |

## 6. Configurations

| Name | What happens |
|---|---|
| **Config 1** (free closing) | Spring link is rigid. Crank, coupler and proximal finger form one four-bar (O2-A-B-O4). The whole finger moves as a one-degree-of-freedom six-bar. |
| **Switch** | The object touches the proximal link and stops it. If the contact force beats the preload (see ρ), the spring yields. |
| **Config 2** (wrapping) | B and D are frozen. The loop B-E-G-D, with the stopped proximal link as ground, becomes a second four-bar that curls the distal link around the object. |

## 7. Test grid and grasp outcome

| Label | Meaning |
|---|---|
| `Ds` | Object diameters tested: 15 to 100 mm in 5 mm steps (18 sizes). |
| `Ys` | Object centre heights above the palm: 25 to 105 mm in 2.5 mm steps (33 heights). |
| `cat` | Grasp outcome for one object: **0** too large to fit when open · **1** no contact in the stroke · **2** distal link or tip touches first (pinch, no switch) · **3** switched but the distal link never touches · **4** switched and wrapped (two contacts per finger). |
| `enclose` | 1 if a category-4 wrap is also an **enclosing wrap**: the proximal and distal contacts sit on opposite sides of the object's equator, so it cannot slip out (frictionless 2-D form-closure test). |
| `spread` | Angle around the object between the proximal and distal contact points (deg). |
| `th2c` | Crank angle at first contact (deg). |
| `mu_c` | Transmission angle at the moment of contact (deg). |

## 8. Output metrics (`candidate_metrics.csv`)

| Column | Meaning |
|---|---|
| `frac_enclose` | **Enclosing wrap area**: fraction of the size × height test grid that ends in an enclosing wrap. Headline score. |
| `frac_wrap` | Fraction that ends in any wrap (category 4). |
| `frac_switch` | Fraction where the finger switches (categories 3 and 4). |
| `frac_distal_first` | Fraction that is pinch-only (category 2). |
| `frac_noncontact` | Fraction with no contact (category 1). |
| `size_cover` | **Sizes wrappable**: fraction of the 18 diameters that can be enclosed at some height. |
| `Dmin_wrap`, `Dmax_wrap` | Smallest and largest diameter that can be enclosed (mm). |
| `depth_window` | **Depth tolerance**: for the sizes that can be wrapped, the average range of heights that still give an enclosing wrap (mm). How forgiving the grasp is to object placement. |
| `switch_window` | Fraction of switched grasps whose ρ lies in the reliable window 0.3–3. |
| `rho_med` | Median ρ over all switched grasps. |
| `spread_mean` | Mean contact spread over all wraps (deg). |
| `mu_min`, `mu_max` | Smallest and largest transmission angle over the free-closing stroke (deg). |
| `th4_open`, `th4_close` | Proximal finger angle when open and at the end of the stroke (deg). |
| `stroke_th2` | Usable crank rotation (deg). |
| `tip_open_x`, `tip_close_x` | Fingertip x position when open and closed (mm). |
| `Dmax_fit` | Largest diameter that fits between the open fingers at 50 mm height (mm). |
| `spring_stroke` | Largest spring length change needed in any wrap (mm). The spring must allow this much travel. |
| `spring_sign` | −1 = spring is compressed (compression spring needed), +1 = extended (extension spring needed). |
| `spring_consistent` | True if the spring moves the same direction in every grasp. |
| `beta_range` | How much the distal angle β changes over free closing (deg). |

## 9. Link-sweep file (`data/sweeps.csv`, `matlab/out/sweep_wrap_area.csv`)

| Column | Meaning |
|---|---|
| `design` | Which design was varied (B0 or C1). |
| `link` | Which link was changed: a, b, c, d, h, g, Lp or Ld. |
| `scale` | Length multiplier, from 0.80 to 1.20 (−20% to +20%). Every other link is kept at its design value. |
| `assembled` | False if the linkage no longer assembles, or the usable stroke is too short (under 30 samples). Those cells are NaN. |
| other columns | Same metrics as section 8, for that modified design. |
