#!/usr/bin/env python3
"""Make/buy, raw stock or purchase spec, and drawing sheet for every part of
D1000, written into each component's metadata so SolidCraft's BOM carries them
(assembly.bom rows -> properties; drawing parts lists read them by name)."""
import json
# Harper's sheet 3 marks all three QTC (KHK) gears "MODIFIED AS SHOWN"; the stock
# sizes are from the KHK catalogue. Nothing else that is bought needs machining.
M, BM, B = "MACHINE", "BUY + MODIFY", "BUY"
MODIFY = {
    237: "DRILL 3× Ø0.2660 AND REAM 3× Ø0.2510 THRU ON Ø3.0000 BC",
    240: "CUT OFF HUB TO 0.3937 LONG, BORE OUT TO Ø0.3440",
    255: "CUT OFF HUB TO 0.3937 LONG, BORE OUT TO Ø0.8750, WELD TO ITEM 2",
}
rows = [  # component ids (one row of the BOM), make_buy, stock / purchase spec, sheet, description
    ([183], M, "Ø1-1/2 4140 STEEL ROD × 7.0", "2", None),
    ([186], M, "Ø2-1/4 STEEL ROD × 1.6", "2", None),
    ([189], M, "Ø2-3/8 STEEL ROD × 1.0", "2", None),
    ([192, 195, 198, 201, 204], M, "SAE 841 BRONZE TUBE 3/8 OD × 1/4 ID × 3", "2",
     "BUSHING, 0.344 OD × 0.250 ID × 0.395"),
    ([207, 210, 213, 216, 219, 222, 225, 228, 231, 234], M, "0.030 PHOSPHOR BRONZE SHEET, 2 × 3", "2",
     "WASHER, THRUST, 0.450 OD × 0.250 ID × 0.030"),
    ([237], BM, "KHK / QTC SI1-60: PLAIN RING, Ø90 mm OD × 10 mm, NO HOLES", "3", None),
    ([240, 243, 246, 249, 252], BM, "KHK / QTC SS1-15: Ø8 mm BORE, 30 mm LONG WITH HUB", "3", None),
    ([255], BM, "KHK / QTC SS1-30: Ø10 mm BORE, 20 mm LONG WITH HUB", "3", None),
    ([258], M, "1/16 STEEL PLATE, 2-1/2 × 4-1/4", "3", None),
    ([261], M, "Ø4-1/4 6061-T6 ALUMINUM ROD × 1.1", "4", None),
    ([264], M, "Ø4-1/4 6061-T6 ALUMINUM ROD × 1.1", "4", None),
    ([267, 270, 273], B, "6203-2RS BALL BEARING 17×40×12, STAINLESS", "1", None),
    ([276, 279], B, "6003-2RS BALL BEARING 17×35×10, STAINLESS", "1", None),
    ([282], B, "6908-2RS (61908) BALL BEARING 40×62×12, STAINLESS", "1", None),
    ([285, 288, 291], B, "1/4-20 × 1-3/4 SOCKET HEAD CAP SCREW, 18-8 SS", "1", None),
    ([294, 297, 300, 303, 306, 309], B, "8-32 × 1/4 BUTTON HEAD SOCKET SCREW, 18-8 SS", "1", None),
    ([312, 315, 318, 321, 324], B, "1/4 × 3/4 DOWEL PIN, HARDENED", "1", None),
    ([327, 330, 333], B, "1/4 × 1 DOWEL PIN, HARDENED", "1",
     "DOWEL PIN, 1/4 X 1 (HUB DOWEL)"),
    ([336, 339], B, "D1400-17 (DIN 471) EXTERNAL RETAINING RING, 17 MM", "1", None),
]
# The hub dowels are a stock 1/4 x 1 pin: the holes are 1.0937 deep in all.
cmds = [{"command": "timeline.edit", "params": {"feature": "Hub Dowel", "set": {"height": "1*u_in"}}}]
for comps, mb, stock, sheet, desc in rows:
    for cid in comps:
        p = {"component": cid, "properties": {"make_buy": mb, "stock": stock, "sheet": sheet}}
        if comps[0] in MODIFY:
            p["properties"]["modify"] = MODIFY[comps[0]]
        if comps[0] == 327:
            p["part_number"] = "1/4 X 1 DOWEL"
        if desc:
            p["description"] = desc
        cmds.append({"command": "component.metadata.set", "params": p})
json.dump({"commands": cmds}, open("batches/bom_metadata.json", "w"), indent=1)
print(len(cmds))
