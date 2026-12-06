#!/usr/bin/env python3
"""Sheet 2 of D1000: axle, sun cage, planet cage, bushing, washer, laid out
after Harper's sheet 2 (dimensions from the same datums he used).

Writes batches/drawing_s2.json: dimensions, notes and balloons for the views
already on the sheet (view ids below). Model points are world mm."""
import json
import math
import sys

OUT = sys.argv[1] if len(sys.argv) > 1 else "batches/drawing_s2.json"
IN = 25.4
SHEET = "2 Axle, Cages, Bushing, Washer"
AX, SC, PC = [122, 184], [107, 187], [122, 190]
BU, WA = [156, 193], [122, 208]
# views
AXS, AXE = "bqs11c54cjv8h", "czw9zvd1jq9ed"      # axle section C-C (235,470), end (490,470)
SCS, SCE = "3xgfmvmx8mqea", "77st32y0ba7v1"      # sun cage section (115,175), end (290,175)
PCK, PCE, PCL = "2r5cp36a4rvp7", "dzdfq9d7fre2k", "d6e1p480596j1"  # cage K-K, end, L-L
BUF, BUE = "7k6jvgc66e63g", "a60v94tq7dfcs"      # bushing 4:1 (615,490), (665,490)
WAF, WAE = "2e8kpyr2783q1", "4fnycq5jz5wqh"      # washer 4:1 (735,490), (785,490)
cmds = []


def mm(v):
    return round(v * IN, 4)


def at(x_in, r_in, deg=45.0):
    """World point at axial x (in) and radius r (in), angle from +Y toward +Z."""
    a = math.radians(deg)
    return [mm(x_in), round(r_in * IN * math.cos(a), 4), round(r_in * IN * math.sin(a), 4)]


def add(view, kind, **kw):
    p = {"view": view, "kind": kind, "decimals": 4}
    p.update(kw)
    cmds.append({"command": "drawing.dimension.add", "params": p})


def faces(view, a, b, path, lt, direction="horizontal", **kw):
    add(view, {"faces": {"a": {"point": a, "path": path}, "b": {"point": b, "path": path},
                         "direction": direction}}, line_through_mm=lt, **kw)


def cyl(view, pt, path, lt, **kw):
    add(view, {"cylinder": {"face": {"point": pt, "path": path}}}, line_through_mm=lt, **kw)


def rad(view, pt, path, tx, **kw):
    add(view, {"radial": {"edge": {"point": pt, "path": path}, "diameter": True}},
        text_to_mm=tx, **kw)


def note(x, y, text, cap=3.5, align="left"):
    cmds.append({"command": "drawing.note.add",
                 "params": {"anchor": {"sheet": SHEET}, "at": [x, y], "content": text,
                            "cap_mm": cap, "align": align}})


def balloon(view, centre, edge_pt, path, sheet_xy):
    cmds.append({"command": "drawing.balloon.add",
                 "params": {"view": view, "edge": {"point": edge_pt, "path": path},
                            "at_edge": "picked",
                            "at": [sheet_xy[0] - centre[0], sheet_xy[1] - centre[1]]}})


# ------------------------------------------------------------------ axle ----
E = 3.375
R_E, R_J, R_G = 0.6386 / 2, 0.6700 / 2, 16.2 / 2 / IN
R_SH, R_COL, R_PR = 0.7950 / 2, 1.3733 / 2, 1.3133 / 2
mid_e_j = (R_E + R_J) / 2
mid_g_j = (R_G + R_J) / 2
endL, endR = at(-E, 0.27, 45), at(E, 0.27, 45)          # end faces, outside the M8 hole
stepL, stepR = at(-E + 1.2067, mid_e_j), at(E - 1.2067, mid_e_j)
g1a, g1b = at(-1.653, mid_g_j), at(-1.6097, mid_g_j)       # groove 1 walls
g2b = at(-1.0625, mid_g_j)                                 # groove 2 right wall
g3b = at(1.3558, mid_g_j)                                  # groove 3 right wall
g4b = at(1.653, mid_g_j)                                   # groove 4 right wall
shoulder = at(-0.5905, (R_J + R_SH) / 2)
collarL = at(-0.5, (R_SH + R_COL) / 2)
collarR = at(-0.47, (R_PR + R_COL) / 2)
seatR = at(-0.25, (R_J + R_PR) / 2)
taperR = [mm(E - 1.0595), 0.0, 7.7]                        # step where the flats run out
# below: rows 10 mm apart, left-end and right-end sets share rows (as Harper)
faces(AXS, endL, stepL, AX, [120, 425])
faces(AXS, g2b, shoulder, AX, [195, 425])
faces(AXS, stepR, endR, AX, [350, 425])
faces(AXS, endL, g1a, AX, [120, 415])
faces(AXS, g4b, endR, AX, [350, 415])
faces(AXS, endL, shoulder, AX, [120, 405])
faces(AXS, g3b, endR, AX, [350, 405])
faces(AXS, endL, collarL, AX, [120, 395])
faces(AXS, seatR, endR, AX, [350, 395])
faces(AXS, endL, endR, AX, [235, 385])
# above
faces(AXS, g1a, g1b, AX, [152, 500])
faces(AXS, collarL, collarR, AX, [210, 518])
faces(AXS, collarL, seatR, AX, [220, 528])
faces(AXS, taperR, endR, AX, [390, 500])
# end view (paper x = 490 + 2Y, y = 470 + 2Z)
rad(AXE, at(-0.47, R_COL, 60), AX, [545, 545])
rad(AXE, at(-0.47, R_PR, 120), AX, [425, 545])
rad(AXE, at(-0.5, R_SH, 240), AX, [425, 400])
rad(AXE, at(E - 1.2067, R_J, 300), AX, [550, 400])
rad(AXE, at(E, R_E, 45), AX, [570, 520])
add(AXE, {"linear": {"a": {"point": [mm(E), 5.045149, 6.349972], "path": AX},
                     "b": {"point": [mm(E), 5.045149, -6.349972], "path": AX},
                     "direction": "vertical"}}, line_through_mm=[440, 470])
note(300, 545, "SQUARE TAPER 2° PER SIDE, 0.5000 ACROSS\nFLATS AT THE END, BOTH ENDS", 3.0)
note(300, 528, "M8×1.0 TAPPED, Ø7.0 mm DRILL 0.79 DP,\nBOTH ENDS (CRANK BOLTS)", 3.0)
note(64, 545, "4× SNAP RING GROOVE Ø0.6378 (16.2 mm)\n× 0.0433 WIDE, FOR D1400-17 RINGS", 3.0)
balloon(AXS, (235, 470), [-55.07482, 6.016800, -6.016800], AX, (78, 355))
note(92, 357, "AXLE  D1000-2-1\n1 REQ'D   MAT'L STEEL   SCALE 2:1", 3.5)

# -------------------------------------------------------------- sun cage ----
XS = 1.3125
face = at(XS, 0.78)
s_flange = at(XS - 0.2059, 0.97)
s_17 = at(XS - 0.2625, 0.82)
s_10 = at(XS - 0.9375, 0.65)
s_0875 = at(XS - 1.1156, 0.47)
s_end = at(XS - 1.4469, 0.406)
b_075 = at(XS - 0.8499, 0.5)
b_1252 = at(XS - 0.7874, 0.657)
# section D-D: paper x = 115 + 2(X - 14.962), y = 175 + 2Z; flange face at x = 152
faces(SCS, s_17, face, SC, [140, 240])
faces(SCS, b_075, face, SC, [140, 250])
faces(SCS, s_0875, face, SC, [140, 260])
faces(SCS, s_flange, face, SC, [140, 110])
faces(SCS, b_1252, face, SC, [140, 100])
faces(SCS, s_10, face, SC, [140, 90])
faces(SCS, s_end, face, SC, [140, 80])
cyl(SCS, at(XS - 1.3, 0.4375, 90), SC, [70, 175])
cyl(SCS, at(XS - 1.0, 0.5, 90), SC, [60, 175])
cyl(SCS, at(XS - 0.6, 1.5748 / 2, 90), SC, [48, 175])
cyl(SCS, at(XS - 0.23, 1.7008 / 2, 90), SC, [36, 175])
# end view: paper x = 290 + 2Y, y = 175 + 2Z
rad(SCE, at(XS, 2.1748 / 2, 135), SC, [215, 250])
rad(SCE, at(XS, 1.378 / 2, 60), SC, [355, 250])
rad(SCE, at(XS - 0.8499, 0.375, 225), SC, [220, 100])
rad(SCE, at(XS - 0.7874, 1.252 / 2, 315), SC, [360, 100])
hy, hz = 0.9689 * IN * math.cos(math.radians(30)), 0.9689 * IN * math.sin(math.radians(30))
rad(SCE, [mm(XS), round(hy + 0.068 * IN, 4), round(hz, 4)], SC, [330, 270],
    override_text="6× 8-32 UNC-2B THRU, EQ SP ON Ø1.9378 BC")
balloon(SCE, (290, 175), at(XS, 2.1748 / 2, 270), SC, (395, 160))
note(409, 162, "SUN GEAR AND BEARING CAGE  D1000-2-2\n1 REQ'D   MAT'L STEEL   SCALE 2:1", 3.5)
note(409, 135, "SUN GEAR (ITEM 8, SHEET 3) SLIDES ONTO THE\nØ0.8750 NOSE AGAINST THE Ø1.0000 SHOULDER\nAND IS WELDED ON.", 3.0)

# ----------------------------------------------------------- planet cage ----
XC0 = -0.5
g0, g1 = XC0 + 0.2711, XC0 + 0.2711 + 0.4577
pL, pR = at(XC0, 1.05), at(XC0 + 0.8218, 1.05)
cb = at(XC0 + 0.03, 0.672)
w0 = [mm(g0), 25.0, 6.0]
w1 = [mm(g1), 25.0, 6.0]
# K-K: paper x = 460 + 2(X + 2.263), y = 300 + 2Z; cage spans x 439..481
faces(PCK, pL, w0, PC, [450, 368])
faces(PCK, w1, pR, PC, [480, 368])
faces(PCK, w0, w1, PC, [460, 380])
faces(PCK, pL, cb, PC, [440, 232])
faces(PCK, pL, pR, PC, [460, 222])
cyl(PCK, at(XC0 + 0.015, R_COL, 90), PC, [425, 300])
faces(PCK, [0.0, 25.0, 12.3825], [0.0, 25.0, -12.3825], PC, [500, 300], direction="vertical")
# end view: paper x = 600 + 2Y, y = 300 + 2Z
PY = 22.5
rad(PCE, [mm(XC0 + 0.8218), round(PY + 0.12475 * IN, 4), 0.0], PC, [655, 385],
    override_text="5× {value} THRU, EQ SP ON Ø1.7717 BC")
rad(PCE, at(XC0 + 0.8218, 2.23 / 2, 135), PC, [540, 375])
rad(PCE, at(XC0 + 0.8218, R_PR, 240), PC, [545, 225])
balloon(PCE, (600, 300), at(XC0 + 0.8218, 2.23 / 2, 300), PC, (560, 200))
note(574, 202, "PLANET CAGE  D1000-2-3\n1 REQ'D   MAT'L STEEL   SCALE 2:1", 3.5)
note(574, 178, "PRESS ONTO THE AXLE (ITEM 1) Ø1.3133 SEAT WITH\n0.001-0.002 INTERFERENCE FIT, FACE AGAINST THE COLLAR.\n5 PLANET WINDOWS 0.9750 × 0.4577, R0.1875 CORNERS, EQ SP.", 3.0)

# ---------------------------------------------------- bushing and washer ----
XB = 0.3949 / 2
faces(BUF, [mm(-XB), PY, 3.8], [mm(XB), PY, 3.8], BU, [615, 515])
rad(BUE, [mm(XB), round(PY + 3.0892, 4), 3.0892], BU, [690, 525])
rad(BUE, [mm(XB), round(PY + 2.2451, 4), -2.2451], BU, [690, 455])
balloon(BUF, (615, 490), [mm(XB), PY, -4.3688], BU, (600, 432))
note(612, 434, "BUSHING  D1000-2-4\n5 REQ'D   MAT'L BRONZE\nSCALE 4:1", 3.5)
XW0, XW1 = -0.22745, -0.19745
faces(WAF, [mm(XW0), PY, 4.5], [mm(XW1), PY, 4.5], WA, [735, 520])
rad(WAE, [mm(XW1), round(PY + 4.0411, 4), 4.0411], WA, [800, 530])
rad(WAE, [mm(XW1), round(PY + 2.2451, 4), -2.2451], WA, [800, 450])
balloon(WAF, (735, 490), [mm(XW1), PY, -5.715], WA, (722, 432))
note(734, 434, "THRUST WASHER  D1000-2-5\n10 REQ'D   MAT'L BRONZE\nSCALE 4:1", 3.5)

with open(OUT, "w") as fh:
    json.dump({"commands": cmds}, fh, indent=1)
print(len(cmds), "steps ->", OUT)
