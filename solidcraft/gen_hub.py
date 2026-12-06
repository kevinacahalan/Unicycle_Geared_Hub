#!/usr/bin/env python3
"""Generate SolidCraft batch files for Greg Harper's epicyclic unicycle hub.

Dimensions come from drawing D1000 sheets 1-4 (epicyc01..04.jpg), which are in
inches. The axle runs along world X, with X = 0 at the middle of the hub and the
axle, and world Z up (the frame tab points up). Sketch points are written as
expressions of the parameters `u_in` (1 in), `u_mm` (1 mm) and `m_g` (the gear
module) so every sketch solves to 0 degrees of freedom.

Usage: gen_hub.py OUTDIR   -> writes stage1.json ... stage5.json and expect.json
"""
import json
import math
import os
import sys

IN = 25.4
OUT = sys.argv[1] if len(sys.argv) > 1 else "."

# Gear data: QTC module 1, 20 deg pressure angle.
MOD = 1.0
PA = math.radians(20)
Z_SUN, Z_PLANET, Z_RING = 30, 15, 60
FACE = 10.0  # mm face width of all three QTC gears
PLANET_R = (Z_SUN + Z_PLANET) * MOD / 2  # 22.5 mm = 1.7717 in BC / 2

stages = {k: [] for k in range(1, 6)}
expect = {}


def f(v):
    return f"{v:.5f}".rstrip("0").rstrip(".") if v != 0 else "0"


def ein(v):
    return f"{f(v)}*u_in"


def emm(v):
    return f"{f(v)}*u_mm"


def eg(v):
    return f"{f(v)}*m_g"


def cmd(stage, command, **params):
    stages[stage].append({"command": command, "params": params})


def revolve_volume(pts_mm):
    """Pappus: polygon in (x, r) mm, revolved about the x axis."""
    s = 0.0
    n = len(pts_mm)
    for i in range(n):
        x0, r0 = pts_mm[i]
        x1, r1 = pts_mm[(i + 1) % n]
        s += (x0 * r1 - x1 * r0) * (r0 + r1)
    return abs(2 * math.pi * s / 6)


def revolve(stage, name, pts, units="in"):
    """pts: list of (x, r); each coordinate a number in `units` or (value, unit)."""
    sk = f"{name} Profile"
    cmd(stage, "sketch.create", plane="XY", name=sk)
    ep, mm = [], []
    for x, r in pts:
        row = []
        mrow = []
        for v in (x, r):
            if isinstance(v, tuple):
                val, u = v
            else:
                val, u = v, units
            row.append(ein(val) if u == "in" else emm(val))
            mrow.append(val * IN if u == "in" else val)
        ep.append(row)
        mm.append(mrow)
    cmd(stage, "sketch.line", points=ep, closed=True)
    cmd(stage, "sketch.finish")
    cmd(stage, "solid.revolve", sketch=sk, axis="x", name=name, body_name=name)
    return revolve_volume(mm)


def cyl(stage, name, dia, x0, length, y=0.0, z=0.0, op="cut", targets=None,
        body=None, dia_unit="in"):
    p = {
        "diameter": ein(dia) if dia_unit == "in" else emm(dia),
        "height": ein(length),
        "base": [ein(x0), ein(y), ein(z)],
        "axis": "X",
        "operation": op,
        "name": name,
    }
    if targets:
        p["targets"] = targets
    if body:
        p["body_name"] = body
    stages[stage].append({"command": "solid.cylinder", "params": p})
    return math.pi * (dia * (IN if dia_unit == "in" else 1)) ** 2 / 4 * length * IN


def polar(r, deg):
    a = math.radians(deg)
    return r * math.cos(a), r * math.sin(a)


def hole_ring(stage, name, target, dia, r, start_deg, count, x0, length):
    y, z = polar(r, start_deg)
    cyl(stage, name, dia, x0, length, y, z, "cut", [target])
    if count > 1:
        cmd(stage, "solid.pattern.circular", features=[name], axis="X",
            count=count, name=f"{name} x{count}")


# ---------------------------------------------------------------- gears ----
def inv(a):
    return math.tan(a) - a


def gap_polygon(z, internal):
    """Polygon (r, theta) of one tooth space centred on theta = 0, in mm/rad."""
    rp = z * MOD / 2
    rb = rp * math.cos(PA)
    if internal:
        # The space of an internal gear is the tooth of an external one.
        r_in, r_root = rp - MOD - 0.5, rp + 1.25 * MOD
        half = lambda r: math.pi / (2 * z) + inv(PA) - inv(math.acos(min(1, rb / r)))
        rs = [r_in + (r_root - r_in) * i / 10 for i in range(11)]
        side = [(r, half(r)) for r in rs]
        pts = side + [(r_root, 0.0)] + [(r, -t) for r, t in reversed(side)]
        return pts
    r_root, r_tip = rp - 1.25 * MOD, rp + MOD
    r_out = r_tip + 0.6 * MOD
    half = lambda r: math.pi / (2 * z) - inv(PA) + (inv(math.acos(rb / r)) if r > rb else 0.0)
    rs = [r_root] + [rb + (r_out - rb) * i / 10 for i in range(11)]
    side = [(r, half(r)) for r in rs]
    # root (bottom) first, around the outside, back down the other flank
    pts = [(r_root, 0.0)] + side + [(r_out, 0.0)] + [(r, -t) for r, t in reversed(side)]
    # drop the duplicated root centre at the end (closed polyline)
    return pts


def poly_area(xy):
    s = 0.0
    for i in range(len(xy)):
        x0, y0 = xy[i]
        x1, y1 = xy[(i + 1) % len(xy)]
        s += x0 * y1 - x1 * y0
    return abs(s) / 2


def gear_cut(stage, name, target, z, internal, x0_in, centre_mm=(0.0, 0.0),
             centre_deg=0.0):
    """One tooth-space cut, then a circular pattern of it round the gear axis."""
    cy, cz = centre_mm
    pts = []
    for r, t in gap_polygon(z, internal):
        a = t + math.radians(centre_deg)
        pts.append([eg(cy + r * math.cos(a)), eg(cz + r * math.sin(a))])
    sk = f"{name} Sketch"
    cmd(stage, "sketch.create", plane="YZ", offset=ein(x0_in - 0.01), name=sk)
    cmd(stage, "sketch.line", points=pts, closed=True)
    cmd(stage, "sketch.finish")
    cmd(stage, "solid.extrude", sketch=sk, distance=emm(FACE + 0.6), operation="cut",
        targets=[target], name=name)
    axis = "X" if (cy, cz) == (0.0, 0.0) else {
        "origin": [ein(x0_in), eg(cy), eg(cz)], "dir": [1, 0, 0]}
    cmd(stage, "solid.pattern.circular", features=[name], axis=axis, count=z,
        name=f"{name} x{z}")


# ================================================================ STAGE 1 ===
# Parameters and the axle (item 1/2): 6.75 in, 17 mm journal, 1.3733 flange,
# snap-ring grooves 1.722 in from each end, JIS square-taper ends 1.2067 long.
cmd(1, "parameters.add", name="u_in", expression="25.4 mm")
cmd(1, "parameters.add", name="u_mm", expression="1 mm")
cmd(1, "parameters.add", name="m_g", expression="1 mm")

R_SH = 17 / 2 / IN          # 0.33465 in journal radius
R_GROOVE = 16.2 / 2 / IN
R_END = 0.6386 / 2
gl0, gl1 = -3.375 + 1.722, -3.375 + 1.722 + 0.0433
axle_pts = [(-3.375, 0), (-3.375, R_END), (-2.1683, R_SH), (gl0, R_SH), (gl0, R_GROOVE),
            (gl1, R_GROOVE), (gl1, R_SH), (-0.5, R_SH), (-0.5, 1.3733 / 2),
            (-0.25, 1.3733 / 2), (-0.25, R_SH), (-gl1, R_SH), (-gl1, R_GROOVE),
            (-gl0, R_GROOVE), (-gl0, R_SH), (2.1683, R_SH), (3.375, R_END), (3.375, 0)]
v_axle = revolve(1, "Axle", axle_pts)


def taper_flats(side):
    """Square taper: 0.5 in across flats at the end, 2 deg per side."""
    s = -1 if side == "L" else 1
    slope = math.tan(math.radians(2))
    af = lambda d_from_end: 0.5 + 2 * slope * d_from_end  # across flats, in
    x_far, x_near = s * 3.45, s * 2.10            # loft runs past both ends
    d_far, d_near = 3.375 - 3.45, 3.375 - 2.10
    names = []
    for x, d, tag in ((x_far, d_far, "End"), (x_near, d_near, "Root")):
        h = af(d) / 2
        sk = f"Taper {side} {tag}"
        cmd(1, "sketch.create", plane="YZ", offset=ein(x), name=sk)
        cmd(1, "sketch.line", points=[[ein(-h), ein(-h)], [ein(h), ein(-h)],
                                      [ein(h), ein(h)], [ein(-h), ein(h)]], closed=True)
        cmd(1, "sketch.finish")
        names.append(sk)
    cmd(1, "solid.loft", sections=[{"sketch": names[0]}, {"sketch": names[1]}],
        operation="new", name=f"Taper Square {side}", body_name=f"Square {side}")
    # Waste = a sleeve over the taper zone minus the square; cut it from the axle.
    x0 = -3.425 if side == "L" else 2.1683
    cyl(1, f"Taper Waste {side}", 1.0, x0, 3.425 - 2.1683, op="new", body=f"Waste {side}")
    cmd(1, "solid.combine", target=f"Waste {side}", tools=[f"Square {side}"],
        operation="cut", name=f"Waste minus square {side}")
    cmd(1, "solid.combine", target="Axle", tools=[f"Waste {side}"], operation="cut",
        name=f"Taper Flats {side}")


taper_flats("L")
taper_flats("R")
# M8 crank-bolt holes, 6.8 mm tap drill x 20 mm deep in each end
cyl(1, "Crank Bolt Hole L", 6.8, -3.375 - 0.05, 0.05 + 20 / IN, op="cut", targets=["Axle"], dia_unit="mm")
cyl(1, "Crank Bolt Hole R", 6.8, 3.375 - 20 / IN, 0.05 + 20 / IN, op="cut", targets=["Axle"], dia_unit="mm")
expect["axle_revolve_mm3"] = v_axle

# ================================================================ STAGE 2 ===
# Hub halves (sheet 4) and ring-gear blank (sheet 3 item 1).
XL_OUT, XL_IN = -1.125, -1.125 + 0.9282      # left hub half
XR_IN, XR_OUT = XL_IN + 0.3937, 1.125         # right hub half (0.9281 wide)
R_DRUM, R_FL, R_REC = 3.5433 / 2, 4.0433 / 2, 2.5 / 2
left_pts = [(XL_OUT, 1.449 / 2), (XL_OUT, R_FL), (XL_OUT + 0.125, R_FL),
            (XL_OUT + 0.125, R_DRUM), (XL_IN, R_DRUM), (XL_IN, R_REC),
            (XL_OUT + 0.5345, R_REC), (XL_OUT + 0.5345, 1.574 / 2),
            (XL_OUT + 0.0625, 1.574 / 2), (XL_OUT + 0.0625, 1.449 / 2)]
right_pts = [(XR_IN, R_REC), (XR_IN, R_DRUM), (XR_OUT - 0.125, R_DRUM),
             (XR_OUT - 0.125, R_FL), (XR_OUT, R_FL), (XR_OUT, 2.4408 / 2),
             (XR_OUT - 0.5474, 2.4408 / 2), (XR_OUT - 0.5474, 2.25 / 2),
             (XR_IN + 0.2281, 2.25 / 2), (XR_IN + 0.2281, R_REC)]
R_RING_TIP = (Z_RING * MOD / 2 - MOD)  # 29 mm
ring_pts = [(XL_IN, (R_RING_TIP, "mm")), (XL_IN, R_DRUM), (XR_IN, R_DRUM),
            (XR_IN, (R_RING_TIP, "mm"))]
expect["left_hub_revolve_mm3"] = revolve(2, "Left Hub Half", left_pts)
expect["right_hub_revolve_mm3"] = revolve(2, "Right Hub Half", right_pts)
expect["ring_blank_mm3"] = revolve(2, "Ring Gear", ring_pts)

# Round the spoke-flange rims (drawing calls the rim a 0.0625 full round).
for hub, x_outer, x_inner in (("Left Hub Half", XL_OUT, XL_OUT + 0.125),
                              ("Right Hub Half", XR_OUT, XR_OUT - 0.125)):
    cmd(2, "solid.fillet", edges=[[x_outer * IN, 0, R_FL * IN], [x_inner * IN, 0, R_FL * IN]],
        radius=1.5, name=f"{hub} Rim Round")

BC = 1.5  # 3.000 in bolt circle radius
# 1/4-20 screws at 90/210/330 deg, 1/4 dowels at 30/150/270, jack screws at 0/120/240
hole_ring(2, "LH Tapped 1/4-20", "Left Hub Half", 0.201, BC, 90, 3, XL_OUT - 0.1, 1.2)
hole_ring(2, "LH Dowel Holes", "Left Hub Half", 0.249, BC, 30, 3, XL_IN - 0.35, 0.36)
hole_ring(2, "Ring Clearance 1/4", "Ring Gear", 0.266, BC, 90, 3, XL_IN - 0.05, 0.5)
hole_ring(2, "Ring Dowel Holes", "Ring Gear", 0.251, BC, 30, 3, XL_IN - 0.05, 0.5)
hole_ring(2, "RH Clearance 1/4", "Right Hub Half", 0.266, BC, 90, 3, XR_IN - 0.05, 1.1)
hole_ring(2, "RH Counterbore", "Right Hub Half", 0.4375, BC, 90, 3, XR_OUT - 0.27, 0.4)
hole_ring(2, "RH Dowel Holes", "Right Hub Half", 0.251, BC, 30, 3, XR_IN - 0.01, 0.36)
hole_ring(2, "RH Jack Screw Holes", "Right Hub Half", 0.201, BC, 0, 3, XR_IN - 0.05, 1.1)
# 18 #41 (0.096 in) spoke holes on 3.7933 BC, left flange offset half a pitch
hole_ring(2, "LH Spoke Holes", "Left Hub Half", 0.096, 3.7933 / 2, 10, 18, XL_OUT - 0.05, 0.25)
hole_ring(2, "RH Spoke Holes", "Right Hub Half", 0.096, 3.7933 / 2, 0, 18, XR_OUT - 0.2, 0.25)

# ================================================================ STAGE 3 ===
# Involute teeth. Sun (30 T) on the stationary sun cage, five 15 T planets on
# the carrier, 60 T ring bolted between the hub halves: 1 + 30/60 = 1.5 : 1.
X_SUN0 = -0.1344                      # sun gear flush with the end of its nose
X_PLANET0 = -0.2289                   # planets between 0.030 bronze washers
cyl(3, "Sun Gear Blank", Z_SUN * MOD + 2 * MOD, X_SUN0, FACE / IN, op="new",
    body="Sun Gear", dia_unit="mm")
cyl(3, "Sun Gear Bore", 1.0, X_SUN0 - 0.05, FACE / IN + 0.1, op="cut", targets=["Sun Gear"])
gear_cut(3, "Sun Tooth Space", "Sun Gear", Z_SUN, False, X_SUN0)
cyl(3, "Planet Blank", Z_PLANET * MOD + 2 * MOD, X_PLANET0, FACE / IN,
    y=PLANET_R / IN, op="new", body="Planet", dia_unit="mm")
cyl(3, "Planet Bore", 0.344, X_PLANET0 - 0.05, FACE / IN + 0.1, y=PLANET_R / IN,
    op="cut", targets=["Planet"])
gear_cut(3, "Planet Tooth Space", "Planet", Z_PLANET, False, X_PLANET0,
         centre_mm=(PLANET_R, 0.0))
# Ring: internal teeth centred on 0 deg so they mesh with planet 1's space there.
gear_cut(3, "Ring Tooth Space", "Ring Gear", Z_RING, True, XL_IN,
         centre_deg=180 / Z_RING)

# ================================================================ STAGE 4 ===
# Planet cage (sheet 2 item 3), pressed on the axle flange.
XC0 = -0.25 - 0.25 - 0.03            # 0.030 lip sits left of the axle flange
cage_pts = [(XC0, 1.3133 / 2), (XC0, 2.23 / 2), (XC0 + 0.8218, 2.23 / 2),
            (XC0 + 0.8218, 1.3133 / 2), (XC0 + 0.8218 - 0.093, 1.3133 / 2),
            (XC0 + 0.8218 - 0.093, 1.3733 / 2), (XC0 + 0.03, 1.3733 / 2),
            (XC0 + 0.03, 1.3133 / 2)]
expect["cage_revolve_mm3"] = revolve(4, "Planet Cage", cage_pts)
gap0, gap1 = XC0 + 0.2711, XC0 + 0.2711 + 0.4577
hole_ring(4, "Cage Planet Windows", "Planet Cage", 0.80, PLANET_R / IN, 0, 5, gap0, gap1 - gap0)
hole_ring(4, "Cage Pin Holes", "Planet Cage", 0.2495, PLANET_R / IN, 0, 5, XC0 - 0.05, 0.93)

# Sun gear and bearing cage (sheet 2 item 2). Its flange face is set so the
# 6908 sits on the right hub's lip and on the cage's 1.7008 shoulder.
XS = 1.3125
sun_pts = [(XS, 1.378 / 2), (XS, 2.1748 / 2), (XS - 0.2059, 2.1748 / 2),
           (XS - 0.2059, 1.7008 / 2), (XS - 0.2625, 1.7008 / 2),
           (XS - 0.2625, 1.5748 / 2), (XS - 0.9375, 1.5748 / 2), (XS - 0.9375, 0.5),
           (XS - 1.4469, 0.5), (XS - 1.4469, 0.875 / 2), (XS - 0.8499, 0.875 / 2),
           (XS - 0.8499, 0.375), (XS - 0.7874, 0.375), (XS - 0.7874, 1.378 / 2)]
expect["sun_cage_revolve_mm3"] = revolve(4, "Sun Cage", sun_pts)
hole_ring(4, "Sun Cage 8-32 Taps", "Sun Cage", 0.136, 1.9378 / 2, 30, 6, XS - 0.3, 0.4)


def bearing(stage, name, d, D, B, xc_in):
    """Deep-groove ball bearing as one body, with the gap between races."""
    ri, ro = d / 2, D / 2
    r1, r2 = ri + 0.32 * (ro - ri), ri + 0.68 * (ro - ri)
    g = 0.6
    a0, a1 = xc_in * IN - B / 2, xc_in * IN + B / 2
    pts = [(a0, ri), (a0, r1), (a0 + g, r1), (a0 + g, r2), (a0, r2), (a0, ro),
           (a1, ro), (a1, r2), (a1 - g, r2), (a1 - g, r1), (a1, r1), (a1, ri)]
    return revolve(stage, name, [((x, "mm"), (r, "mm")) for x, r in pts])


x6203_L = -3.375 + 1.722 - 12 / IN / 2
expect["bearings_mm3"] = sum([
    bearing(4, "Frame Bearing L 6203", 17, 40, 12, x6203_L),
    bearing(4, "Frame Bearing R 6203", 17, 40, 12, -x6203_L),
    bearing(4, "Hub Bearing L 6203", 17, 40, 12, XL_OUT + 0.0625 + 6 / IN),
    bearing(4, "Hub Bearing R 6908", 40, 62, 12, XS - 0.2625 - 6 / IN),
    bearing(4, "Sun Bearing 6003 A", 17, 35, 10, XS - 0.7874 + 5 / IN),
    bearing(4, "Sun Bearing 6003 B", 17, 35, 10, XS - 5 / IN),
])

# Snap rings (D1400-17) in the axle grooves
for side, s in (("L", -1), ("R", 1)):
    xc = s * (3.375 - 1.722 - 0.0433 / 2)
    revolve(4, f"Snap Ring {side}", [((xc * IN - 0.5, "mm"), (16.2 / 2, "mm")),
                                      ((xc * IN - 0.5, "mm"), (11.0, "mm")),
                                      ((xc * IN + 0.5, "mm"), (11.0, "mm")),
                                      ((xc * IN + 0.5, "mm"), (16.2 / 2, "mm"))])

# Planet pins, bushings and bronze washers, then 5 copies round the axle.
PY = PLANET_R / IN
cyl(4, "Planet Bushing", 0.344, X_PLANET0, FACE / IN, y=PY, op="new", body="Planet Bushing")
cyl(4, "Planet Bushing Bore", 0.25, X_PLANET0 - 0.01, FACE / IN + 0.02, y=PY, op="cut",
    targets=["Planet Bushing"])
for tag, x0 in (("L", X_PLANET0 - 0.03), ("R", X_PLANET0 + FACE / IN)):
    cyl(4, f"Planet Washer {tag}", 0.45, x0, 0.03, y=PY, op="new", body=f"Planet Washer {tag}")
    cyl(4, f"Planet Washer {tag} Bore", 0.25, x0 - 0.01, 0.05, y=PY, op="cut",
        targets=[f"Planet Washer {tag}"])
cyl(4, "Planet Pin", 0.25, XC0 + 0.8218 - 0.75, 0.75, y=PY, op="new", body="Planet Pin")
cmd(4, "solid.pattern.circular",
    bodies=["Planet", "Planet Bushing", "Planet Washer L", "Planet Washer R", "Planet Pin"],
    axis="X", count=5, name="Planet Set x5")

# Frame tab connector (sheet 3 item 4): 1/16 plate, 2.5 disc, 0.75 arm, 4.25 tall.
cyl(4, "Frame Tab Disc", 2.5, XS, 0.0625, op="new", body="Frame Tab")
cmd(4, "solid.box", length=ein(0.0625), width=ein(0.75), height=ein(3.0),
    center=[ein(XS + 0.03125), 0, ein(1.5)], operation="join", targets=["Frame Tab"],
    name="Frame Tab Arm")
cyl(4, "Frame Tab Bore", 1.25, XS - 0.05, 0.2, op="cut", targets=["Frame Tab"])
hole_ring(4, "Frame Tab 8-32 Clear", "Frame Tab", 0.177, 1.9378 / 2, 30, 6, XS - 0.05, 0.2)
cmd(4, "solid.fillet", edges=[[(XS + 0.03125) * IN, 0.375 * IN, 3.0 * IN],
                              [(XS + 0.03125) * IN, -0.375 * IN, 3.0 * IN]],
    radius=ein(0.125), name="Frame Tab Corner Rounds")

# Fasteners: 3 SHCS 1/4-20 x 1 3/4, 6 button head 8-32 x 1/4, 3 hub dowels.
xh = XR_OUT - 0.27
cyl(4, "Cap Screw Head", 0.375, xh, 0.25, y=0, z=BC, op="new", body="Cap Screw 1/4-20")
cyl(4, "Cap Screw Shank", 0.25, xh - 1.75, 1.75, y=0, z=BC, op="join", targets=["Cap Screw 1/4-20"])
cmd(4, "solid.pattern.circular", bodies=["Cap Screw 1/4-20"], axis="X", count=3,
    name="Cap Screws x3")
by, bz = polar(1.9378 / 2, 30)
cyl(4, "Button Head", 0.27, XS + 0.0625, 0.075, y=by, z=bz, op="new", body="Button Screw 8-32")
cyl(4, "Button Shank", 0.164, XS + 0.0625 - 0.25, 0.25, y=by, z=bz, op="join",
    targets=["Button Screw 8-32"])
cmd(4, "solid.pattern.circular", bodies=["Button Screw 8-32"], axis="X", count=6,
    name="Button Screws x6")
dy, dz = polar(BC, 30)
cyl(4, "Hub Dowel", 0.25, XL_IN - 0.35, 0.35 + 0.3937 + 0.35, y=dy, z=dz, op="new", body="Hub Dowel")
cmd(4, "solid.pattern.circular", bodies=["Hub Dowel"], axis="X", count=3, name="Hub Dowels x3")

# ================================================================ STAGE 5 ===
def copies(name, n):
    return [name] + [f"{name} ({i})" for i in range(2, n + 1)]


looks = {
    "#d4d8dc": ["Left Hub Half", "Right Hub Half"],                                  # aluminium
    "#9aa1a8": ["Axle", "Planet Cage", "Sun Cage", "Frame Tab"],                      # steel
    "#7d8590": ["Ring Gear", "Sun Gear"] + copies("Planet", 5),                       # gear steel
    "#4a4f57": ["Frame Bearing L 6203", "Frame Bearing R 6203", "Hub Bearing L 6203",
                "Hub Bearing R 6908", "Sun Bearing 6003 A", "Sun Bearing 6003 B"],    # bearings
    "#b8935a": copies("Planet Bushing", 5) + copies("Planet Washer L", 5)
               + copies("Planet Washer R", 5),                                       # bronze
    "#34363b": copies("Planet Pin", 5) + copies("Cap Screw 1/4-20", 3)
               + copies("Button Screw 8-32", 6) + copies("Hub Dowel", 3)
               + ["Snap Ring L", "Snap Ring R"],                                     # black oxide
}
for color, bodies in looks.items():
    cmd(5, "appearance.assign", bodies=bodies, color=color,
        pbr={"metallic": 0.25, "roughness": 0.45, "dielectric_ior": 1.5})

os.makedirs(OUT, exist_ok=True)
for k, steps in stages.items():
    with open(os.path.join(OUT, f"stage{k}.json"), "w") as fh:
        json.dump({"commands": steps}, fh, indent=1)
with open(os.path.join(OUT, "expect.json"), "w") as fh:
    json.dump(expect, fh, indent=1)
print({k: len(v) for k, v in stages.items()})
print(json.dumps(expect, indent=1))
