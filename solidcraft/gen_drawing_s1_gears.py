#!/usr/bin/env python3
"""Sheet 1 of D1000: a second end view with the gear train showing in mesh, as on
Harper's sheet 1. It is the end view again with the right hub half, the cages and
everything outboard of the gears hidden. Section A-A and the end view move up to
make room. gen_drawing_s1_gears.py view  -> the view and layout;
gen_drawing_s1_gears.py notes <view id> -> its balloons and caption."""
import json
import math
import sys

SHEET = "1 Assembly"
END, AA = "bffd97gms4q8h", "9bvee8bhwfkfr"
CX, CY, TOP = 535, 117, 393       # gear view centre; centre height of the top row
cmds = []


def c(command, **p):
    cmds.append({"command": command, "params": p})


if sys.argv[1] == "view":
    c("drawing.view.edit", view=AA, set={"place": {"at": [220, TOP]}})
    c("drawing.view.edit", view=END, set={"place": {"at": [CX, TOP]}})
    c("drawing.view.copy_to_sheet", view=END, sheet=SHEET, position_mm=[CX, 160], with_linked=False)
else:
    view = sys.argv[2]
    hide = [[143, 265], [143, 283],                                   # right hub half, 6908
            [107, 187], [107, 259], [107, 271], [107, 277], [107, 280],   # sun cage, tab, bearings
            [122, 190], [122, 340], [122, 352],                       # planet cage, right snap rings
            [143, 286], [143, 289], [143, 292]]                       # cap screws
    hide += [[107, i] for i in range(295, 311, 3)]                    # button head screws
    hide += [[122, i] for i in range(223, 236, 3)]                    # right thrust washers
    c("drawing.view.edit", view=view, set={"hide": hide, "line_group": "0.35",
                                           "place": {"at": [CX, CY]}})

    def balloon(path, x, r, deg, at, planet=None):
        y0 = z0 = 0.0
        if planet is not None:
            y0, z0 = (22.5 * f(math.radians(planet)) for f in (math.cos, math.sin))
        a = math.radians(deg)
        c("drawing.balloon.add", view=view, at_edge="picked", at=[at[0] - CX, at[1] - CY],
          edge={"point": [x, y0 + r * math.cos(a), z0 + r * math.sin(a)], "path": path})

    balloon([107, 256], 5.00126, 0.4375 * 25.4, 36, (648, 201))                # 8 sun gear
    balloon([143, 238], 5.00126, 3.5433 * 12.7, 10, (652, 140))                # 6 ring gear
    balloon([168, 250], 4.99999, 8.5, 132, (412, 120), planet=216)             # 7 planet
    balloon([168, 202], 0.19745 * 25.4, 0.172 * 25.4, 200, (412, 82), planet=216)   # 4 bushing
    balloon([122, 322], 0.3218 * 25.4, 3.175, 215, (420, 50), planet=216)      # 17 planet pin
    c("drawing.note.add", anchor={"sheet": SHEET}, at=[382, 207], cap_mm=5, align="left",
      content="GEARS IN MESH")
    c("drawing.note.add", anchor={"sheet": SHEET}, at=[382, 197], cap_mm=2.5, align="left",
      content="RIGHT HUB HALF (11), CAGES (2, 3) AND\nPARTS OUTBOARD OF THEM REMOVED")
json.dump({"commands": cmds}, open(f"batches/drawing_s1_gears_{sys.argv[1]}.json", "w"), indent=1)
print(len(cmds))
