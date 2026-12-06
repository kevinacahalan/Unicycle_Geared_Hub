#!/usr/bin/env python3
"""Batch that brings the hub model in line with Harper's D1000 sheets 1-4.

Run once against the design built by gen_hub.py (stages 1-8). Each change is
listed with the sheet it comes from:

- Axle (sheet 2 item 1): 0.6700 journal, 0.6386 turned end to 1.2067 with the
  square-taper flats only over the end 1.0595, a 0.7950 shoulder from 2.7845 to
  2.875, a 0.030 x 1.3733 collar then 1.3133 for the cage press fit, and four
  0.0433 snap-ring grooves: 1.722 from each end, against the left hub bearing
  (2.3125 from the left end) and against the sun-cage bearings (2.0192 from the
  right end). Sheet 1 lists 4 snap rings.
- Planet cage (sheet 2 item 3): bore 1.3133 with a 1.3733 x 0.030 counterbore,
  face flush with the axle collar; planet windows 0.975 wide radial slots with
  R0.1875 corners, leaving the triangular webs the end view shows.
- Planets, bushings, washers, pins move with the cage; the bushing is 0.3949.
- Sun cage (sheet 2 item 2): 0.8750 nose 0.3313 long ahead of a 1.0000 shoulder,
  0.7500 bore, 1.2520 relief behind the bearings. Sun gear (sheet 3 item 3):
  0.8750 bore, seated on the shoulder, so sun, planets and ring line up.
- Hub halves (sheet 4): spoke holes on the left on the horizontal axis, on the
  right on the vertical axis; countersunk both sides; 1/8 pilot holes through
  behind the dowel holes.
"""
import json
import math
import sys

OUT = sys.argv[1] if len(sys.argv) > 1 else "fix_reference.json"
IN = 25.4
steps = []


def f(v):
    return f"{v:.5f}".rstrip("0").rstrip(".") if abs(v) > 1e-12 else "0"


def ein(v):
    return f"{f(v)}*u_in"


def cmd(command, **params):
    steps.append({"command": command, "params": params})


def polar(r, deg):
    a = math.radians(deg)
    return r * math.cos(a), r * math.sin(a)


def replace_profile(name, pts, n_old):
    """Redraw a closed profile in its own sketch: the old polyline had n_old corners."""
    cmd("sketch.edit", sketch=f"{name} Profile")
    old = [f"l{i}" for i in range(1, n_old + 1)] + [f"p{i}" for i in range(1, n_old + 1)]
    cmd("sketch.delete", entities=old)
    cmd("sketch.line", points=[[ein(x), ein(r)] for x, r in pts], closed=True)
    cmd("sketch.finish")


def cyl_base(feature, x, y=0.0, z=0.0, height=None, dia=None):
    s = {"base": [ein(x), ein(y), ein(z)]}
    if height is not None:
        s["height"] = ein(height)
    if dia is not None:
        s["radius"] = f"({ein(dia)}) / 2"
    cmd("timeline.edit", feature=feature, set=s)


cmd("edit.checkpoint", name="before reference fix")

# ------------------------------------------------------------------ axle ----
R_E, R_J, R_G = 0.6386 / 2, 0.6700 / 2, 16.2 / 2 / IN
R_SH, R_COL, R_PR = 0.7950 / 2, 1.3733 / 2, 1.3133 / 2
E = 3.375
grooves = [(-E + 1.722, -E + 1.7653),          # left frame bearing
           (-E + 2.2692, -E + 2.3125),         # left hub bearing
           (E - 2.0625, E - 2.0192),           # sun-cage bearings
           (E - 1.7653, E - 1.722)]            # right frame bearing
axle = [(-E, 0), (-E, R_E), (-E + 1.2067, R_E), (-E + 1.2067, R_J)]
for i, (g0, g1) in enumerate(grooves):
    if i == 2:   # shoulder, collar and cage seat sit between grooves 2 and 3
        axle += [(-E + 2.7845, R_J), (-E + 2.7845, R_SH), (-0.5, R_SH), (-0.5, R_COL),
                 (-0.47, R_COL), (-0.47, R_PR), (-0.25, R_PR), (-0.25, R_J)]
    axle += [(g0, R_J), (g0, R_G), (g1, R_G), (g1, R_J)]
axle += [(E - 1.2067, R_J), (E - 1.2067, R_E), (E, R_E), (E, 0)]
replace_profile("Axle", axle, 18)
# square-taper flats only over the end 1.0595
cmd("timeline.edit", feature="Taper Waste L", set={"height": ein(1.0595 + 0.05)})
cyl_base("Taper Waste R", E - 1.0595, height=1.0595 + 0.05)

# ----------------------------------------------------------- planet cage ----
XC0 = -0.5
replace_profile("Planet Cage", [(XC0, R_COL), (XC0, 2.23 / 2), (XC0 + 0.8218, 2.23 / 2),
                                (XC0 + 0.8218, R_PR), (XC0 + 0.03, R_PR), (XC0 + 0.03, R_COL)], 8)
PY = 22.5 / IN
cyl_base("Cage Pin Holes", XC0 - 0.05, PY, 0)
cmd("timeline.delete", features=["Cage Planet Windows x5", "Cage Planet Windows"])
cmd("timeline.roll_to", feature="Cage Pin Holes x5")
g0, g1 = XC0 + 0.2711, XC0 + 0.2711 + 0.4577
cmd("sketch.create", plane="XZ", name="Cage Window Sketch")
cmd("sketch.rectangle.rounded", p0=[ein(g0), ein(-0.4875)], p1=[ein(g1), ein(0.4875)],
    radius=ein(0.1875))
cmd("sketch.finish")
cmd("solid.extrude", sketch="Cage Window Sketch", distance=ein(1.3), direction="positive",
    operation="cut", targets=["Planet Cage"], name="Cage Planet Window")
cmd("solid.pattern.circular", features=["Cage Planet Window"], axis="X", count=5,
    name="Cage Planet Windows x5")

# ----------------------------------------------------- hub halves (sheet 4) ----
cmd("timeline.roll_to", feature="RH Spoke Holes x18")
XL_OUT, XL_IN = -1.125, -1.125 + 0.9282
XR_IN, XR_OUT = XL_IN + 0.3937, 1.125
RS = 3.7933 / 2
cyl_base("LH Spoke Holes", XL_OUT - 0.05, *polar(RS, 0))
cyl_base("RH Spoke Holes", XR_OUT - 0.2, *polar(RS, 10))
for tag, body, x0, deg in (("LH", "Left Hub Half", XL_OUT - 0.05, 30),
                           ("RH", "Right Hub Half", XR_IN - 0.05, 30)):
    y, z = polar(1.5, deg)
    cmd("solid.cylinder", diameter=ein(0.125), height=ein(1.03), base=[ein(x0), ein(y), ein(z)],
        axis="X", operation="cut", targets=[body], name=f"{tag} Dowel Pilot Holes")
    cmd("solid.pattern.circular", features=[f"{tag} Dowel Pilot Holes"], axis="X", count=3,
        name=f"{tag} Dowel Pilot Holes x3")
for tag, body, faces, phase in (("LH", "Left Hub Half", (XL_OUT, XL_OUT + 0.125), 0),
                                ("RH", "Right Hub Half", (XR_OUT, XR_OUT - 0.125), 10)):
    edges = []
    for x in faces:
        for k in range(18):
            y, z = polar(RS + 0.048, phase + 20 * k)
            edges.append([round(x * IN, 4), round(y * IN, 4), round(z * IN, 4)])
    cmd("solid.chamfer", edges=edges, distance=ein(0.012), body=body,
        name=f"{tag} Spoke Hole Countersinks")

# ------------------------------------------------- gears and planet set ----
cmd("timeline.roll_to_end")
XP = -0.19685           # planet centred on the ring and the cage gap
cyl_base("Planet Blank", XP, PY, 0)
cyl_base("Planet Bore", XP - 0.05, PY, 0)
cmd("timeline.edit", feature="Planet Tooth Space Sketch", set={"plane.distance": ein(XP - 0.01)})
XB = -0.3949 / 2
cyl_base("Planet Bushing", XB, PY, 0, height=0.3949)
cyl_base("Planet Bushing Bore", XB - 0.01, PY, 0, height=0.3949 + 0.02)
cyl_base("Planet Washer L", XB - 0.03, PY, 0)
cyl_base("Planet Washer L Bore", XB - 0.04, PY, 0)
cyl_base("Planet Washer R", -XB, PY, 0)
cyl_base("Planet Washer R Bore", -XB - 0.01, PY, 0)
cyl_base("Planet Pin", XC0 + 0.8218 - 0.75, PY, 0)

XS = 1.3125
replace_profile("Sun Cage", [
    (XS, 1.378 / 2), (XS, 2.1748 / 2), (XS - 0.2059, 2.1748 / 2), (XS - 0.2059, 1.7008 / 2),
    (XS - 0.2625, 1.7008 / 2), (XS - 0.2625, 1.5748 / 2), (XS - 0.9375, 1.5748 / 2),
    (XS - 0.9375, 0.5), (XS - 1.1156, 0.5), (XS - 1.1156, 0.4375), (XS - 1.4469, 0.4375),
    (XS - 1.4469, 0.375), (XS - 0.8499, 0.375), (XS - 0.8499, 1.252 / 2),
    (XS - 0.7874, 1.252 / 2), (XS - 0.7874, 1.378 / 2)], 14)
XSUN = XS - 1.1156 - 0.3937        # sun gear against the 1.0000 shoulder
cyl_base("Sun Gear Blank", XSUN)
cyl_base("Sun Gear Bore", XSUN - 0.05, dia=0.875)
cmd("timeline.edit", feature="Sun Tooth Space Sketch", set={"plane.distance": ein(XSUN - 0.01)})

# ----------------------------------------------- the two extra snap rings ----
cmd("occurrence.copy", component="Snap Ring L",
    translate=[round(((grooves[1][0] + grooves[1][1]) - (grooves[0][0] + grooves[0][1])) / 2 * IN, 5), 0, 0])
cmd("occurrence.copy", component="Snap Ring R",
    translate=[round(((grooves[2][0] + grooves[2][1]) - (grooves[3][0] + grooves[3][1])) / 2 * IN, 5), 0, 0])

with open(OUT, "w") as fh:
    json.dump({"commands": steps}, fh, indent=1)
print(len(steps), "steps ->", OUT)
