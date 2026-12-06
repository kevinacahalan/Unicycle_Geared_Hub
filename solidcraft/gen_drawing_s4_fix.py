#!/usr/bin/env python3
"""Sheet 4 of D1000 aligned with Harper's sheet 4: his datums (0.5345 from the
left hub's outer face, 0.7000 from the right hub's outer face), his hole
callouts with the bolt circles in them (#41 spoke holes countersunk both sides,
dowel holes 0.35 deep with 1/8 pilots, jack screws), the spoke-hole callouts
the model change lost, the hole phasing notes, and item balloons."""
import json
D = "5gpw19fv3qxeh"
SHEET = "4 Hub Halves"
LH, RH = [143, 262], [143, 265]
LE, LS, RE, RS = "ebyt8sa0203bm", "6m2se6majtyfq", "avgb3rsatjq0h", "4w3gwpsk80wds"
cmds = []
def c(command, **p):
    cmds.append({"command": command, "params": p})
def faces(view, a, b, path, lt):
    c("drawing.dimension.add", view=view, decimals=4, line_through_mm=lt,
      kind={"faces": {"a": {"point": a, "path": path}, "b": {"point": b, "path": path},
                      "direction": "horizontal"}})
def rad(view, pt, path, tx, text):
    c("drawing.dimension.add", view=view, decimals=4, text_to_mm=tx, override_text=text,
      kind={"radial": {"edge": {"point": pt, "path": path}, "diameter": True}})
def ovr(dim, text):
    c("drawing.dimension.edit", dimension=dim, set={"override_text": text})

# lost spoke callouts and the R BC dimensions (the bolt circles go into the callouts)
c("selection.delete", items=[{"type": "drawing", "drawing": D, "object": o} for o in
  ("ebzf5em4fwyb5", "fe4f8524e0whd", "8vdkkvq45bjaq", "dq9b97d127j98",
   "8nqf83q93z6zh", "eyt2sypf30gxx", "b796dbakwb75m")])
BC = "EQ SP ON Ø3.0000 BC"
SPOKE = "18× #41 ({value}) THRU, CSK BOTH SIDES,\nEQ SP ON Ø3.7933 BC"
# ---- left hub half (end view sees the mating face; paper = 160 + 2Y, 400 + 2Z)
ovr("38p4snm7m228k", "3× 1/4-20 UNC-2B THRU ({value} TAP DRILL), " + BC)
ovr("60fx8yse563yv", "3× {value} REAM × 0.35 DP FOR 1/4 DOWEL PIN,\nØ0.1250 PILOT THRU, " + BC)
rad(LE, [-25.7048, 49.0371, 0.8621], LH, [250, 312], SPOKE)
# 0.5345 from the outer face to the bearing-seat step, as Harper dimensions it
faces(LS, [-28.575, 20.0352, 17.16143], [-14.9987, 2.44689, 25.40754], LH, [335, 265])
c("drawing.note.edit", note="2090w66dyf3dy", set={"at": [160, 205], "content":
  "LEFT HUB HALF  D1000-4-1\n1 REQ'D   MAT'L ALUMINUM   SCALE 2:1\n"
  "DOWEL HOLES MIDWAY BETWEEN TAPPED HOLES (60° FROM EACH)\n"
  "SPOKE HOLES ON 20°, ONE 90° FROM EACH TAPPED HOLE"})
c("drawing.balloon.add", view=LE, edge={"point": [-4.99872, -15.39098, -42.28618], "path": LH},
  at_edge="picked", at=[-115, -183])
# ---- right hub half (end view sees the outer face; paper = 540 + 2Y, 400 + 2Z)
ovr("6b40p95s66r3t", "3× 1/4-20 UNC-2B THRU ({value} TAP DRILL), JACK SCREWS, " + BC)
ovr("9prs0zn3ze9a3", "3× {value} THRU (1/4-20 CLEARANCE), " + BC)
ovr("dacnxwzq385kq", "3× {value} C'BORE FOR 1/4-20 SHCS")
rad(RE, [28.2702, 0.8621, 49.0371], RH, [430, 532], SPOKE)
rad(RE, [28.575, 34.1181, 20.1725], RH, [640, 540],
    "3× {value} PILOT THRU, " + BC + ";\nØ0.2510 × 0.35 DP FROM THE MATING FACE FOR 1/4 DOWEL PIN")
# 0.7000 from the outer face to the bearing lip, as Harper dimensions it
faces(RS, [10.795, 26.41795, -13.66758], [28.575, -2.43539, -36.37472], RH, [760, 242])
c("drawing.note.edit", note="2h0edrck3a488", set={"at": [560, 205], "content":
  "RIGHT HUB HALF  D1000-4-2\n1 REQ'D   MAT'L ALUMINUM   SCALE 2:1\n"
  "DOWEL HOLES MIDWAY BETWEEN C'BORES\n"
  "JACK SCREW HOLES 30° FROM THE NEAREST C'BORE\n"
  "ONE SPOKE HOLE ON EACH C'BORE AXIS"})
c("drawing.balloon.add", view=RE, edge={"point": [28.575, -10.60272, -29.13081], "path": RH},
  at_edge="picked", at=[-105, -183])
json.dump({"commands": cmds}, open("batches/drawing_s4_fix.json", "w"), indent=1)
print(len(cmds))
