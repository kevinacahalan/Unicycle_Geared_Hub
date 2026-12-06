#!/usr/bin/env python3
"""Sheet 3 of D1000 brought closer to Harper's sheet 3: bolt circles stated in
the hole callouts (as he wrote them), the frame tab's 4.2500 overall, the sun
gear weld note, item balloons, and a lighter ring-gear section."""
import json
D = "5gpw19fv3qxeh"
RING, SUN, TAB, PLANET = "2z170bs7zqrf7", "6x8v23caxhhak", "7sz4bdzmk2fcf", "d98zaab2rgjjd"
cmds = []
def c(command, **p):
    cmds.append({"command": command, "params": p})
# ring gear (item 6)
c("selection.delete", items=[{"type": "drawing", "drawing": D, "object": o}
                             for o in ("9j7g1jx26rqnx", "39hr824rw5mmz", "78x7vyfkn843k")])
c("drawing.dimension.edit", dimension="0smqc7zgr8ejm",
  set={"override_text": "3× {value} THRU (1/4-20 CLEARANCE), EQ SP ON Ø3.0000 BC"})
c("drawing.dimension.edit", dimension="89rranbn2f1ta",
  set={"override_text": "3× {value} REAM THRU FOR 1/4 DOWEL PIN, EQ SP ON Ø3.0000 BC"})
c("drawing.view.edit", view="crwef18jgmv50", set={"tangent_edges": "hide"})
c("drawing.balloon.add", view=RING, edge={"point": [5.00126, -22.5, -38.97114], "path": [143, 238]},
  at_edge="picked", at=[-60, -120])
# planet (item 7)
c("drawing.balloon.add", view=PLANET, edge={"point": [4.99999, 21.005876, -4.105335], "path": [156, 241]},
  at_edge="picked", at=[-20, -72])
# sun gear (item 8)
c("drawing.balloon.add", view=SUN, edge={"point": [5.00126, -3.800712, -10.442379], "path": [107, 256]},
  at_edge="picked", at=[-20, -75])
c("drawing.note.add", anchor={"sheet": "3 Ring Gear, Planet, Sun Gear, Frame Tab"}, at=[190, 62],
  content="WELD ONTO THE SUN GEAR AND BEARING CAGE (ITEM 2, SHEET 2):\n"
          "Ø0.8750 BORE ON ITS NOSE, FACE AGAINST THE Ø1.0000 SHOULDER",
  cap_mm=3.0, align="centre")
# frame tab (item 9)
c("drawing.dimension.edit", dimension="683nrz5rczps0",
  set={"override_text": "6× {value} THRU (8-32 CLEARANCE), EQ SP ON Ø1.9378 BC"})
# 4.2500 overall on the edge view, as Harper has it: tab-end round to the disc rim
c("drawing.dimension.add", view="dtbhc7sz836a2",
  kind={"silhouettes": {"a": {"face": {"point": [34.13, 8.595, 75.27], "path": [107, 259]}, "side": "far"},
                        "b": {"face": {"point": [34.13, -22.45, -22.45], "path": [107, 259]}, "side": "far"},
                        "direction": "vertical"}},
  decimals=4, line_through_mm=[665, 200])
c("drawing.balloon.add", view=TAB, edge={"point": [34.925, -22.450640, -22.450640], "path": [107, 259]},
  at_edge="picked", at=[-80, -155])
json.dump({"commands": cmds}, open("batches/drawing_s3_fix.json", "w"), indent=1)
print(len(cmds))
