#!/usr/bin/env python3
"""Sheet 5 of D1000: the bill of materials as three tables: parts to machine, stock
gears to buy and then modify, and parts to buy. All three are native SolidCraft
parts lists of the design, filtered so that each part is in exactly one of them
(make_buy and modify come from gen_bom_metadata.py). Also gives sheet 1's parts
list a MAKE/BUY column and sheet 1 its assembly notes."""
import json
SHEET = "5 Bill of Materials"
cmds = []
def c(command, **p):
    cmds.append({"command": command, "params": p})
def col(name, heading, key, width, align="left"):
    return {"name": name, "heading": heading, "align": align, "width_mm": width,
            "content": [{"field": {"source": "row", "key": key}}]}
ITEM = col("item", "ITEM", "item", 16, "centre")
QTY = col("qty", "QTY", "quantity", 14, "centre")
PN = col("part_number", "PART NO.", "part_number", 54)
DESC = col("description", "DESCRIPTION", "description", 120)
MAT = col("material", "MAT'L", "material", 30)
MB = col("make_buy", "MAKE/BUY", "make_buy", 44)
SHT = col("sheet", "SHEET", "sheet", 20, "centre")

c("drawing.sheet.add", after="4 Hub Halves", name=SHEET, title_block_overrides={
    "title": "BILL OF MATERIALS", "document_type": "Parts list", "document_status": "Released",
    "department": "Drive components", "revision": "3", "material": "SEE LIST", "finish": "-",
    "mass": "-", "scale": "NONE", "general_tolerances": "Quantities are per hub. Item numbers match the balloons on sheets 1-4."})
def section(y, title, subtitle, columns, filt):
    c("drawing.note.add", anchor={"sheet": SHEET}, at=[30, y], cap_mm=6, align="left", content=title)
    c("drawing.note.add", anchor={"sheet": SHEET}, at=[30, y - 9], cap_mm=3, align="left", content=subtitle)
    c("drawing.table.add", sheet=SHEET, kind="parts_list", set={
        "columns": columns, "filter": filt, "place": {"at": [30, y - 15]}, "row_height_mm": 8, "cap_mm": 3.5})


section(560, "PARTS TO MACHINE", "Made from raw stock. Drawings on the sheet given.",
        [ITEM, QTY, PN, DESC, MAT, MB, col("stock", "RAW STOCK / STARTING PART", "stock", 140), SHT],
        {"text": [{"column": "make_buy", "contains": "MACHINE"}]})
section(452, "PARTS TO BUY, THEN MODIFY",
        "Stock gears. The teeth are used as bought; only the bores, holes and hubs are machined. "
        'Harper\'s sheet 3 calls all three "modified as shown".',
        [ITEM, QTY, PN, DESC, MB, col("stock", "BUY THIS", "stock", 170),
         col("modify", "THEN DO THIS", "modify", 190), SHT],
        {"text": [{"column": "make_buy", "contains": "MODIFY"}]})
section(376, "PARTS TO BUY", "Off-the-shelf parts, used as bought.",
        [ITEM, QTY, PN, DESC, MB, col("stock", "PURCHASE SPECIFICATION", "stock", 150), SHT],
        {"only": "purchased"})
# sheet 1's parts list gets the MAKE/BUY column (MAT'L and stock live on sheet 5)
c("drawing.table.edit", table="1d34n8rbkzwhd", set={
    "columns": [col("item", "ITEM", "item", 11, "centre"), col("qty", "QTY", "quantity", 9, "centre"),
                col("part_number", "PART NO.", "part_number", 34), col("description", "DESCRIPTION", "description", 74),
                col("make_buy", "MAKE/BUY", "make_buy", 31)]})
c("drawing.note.add", anchor={"sheet": "1 Assembly"}, at=[30, 98], cap_mm=3.5, align="left", content=
  "ASSEMBLY NOTES\n"
  "1. PRESS PLANET CAGE (3) ONTO AXLE (1), FACE AGAINST THE Ø1.3733 COLLAR, 0.001-0.002 INTERFERENCE.\n"
  "2. WELD SUN GEAR (8) ONTO SUN GEAR AND BEARING CAGE (2) AGAINST THE Ø1.0000 SHOULDER.\n"
  "3. EACH PLANET (7) RUNS ON A BUSHING (4) BETWEEN TWO WASHERS (5), ON A DOWEL PIN (17) PRESSED INTO THE CAGE.\n"
  "4. HUB DOWELS (18) ALIGN LH HUB (10), RING GEAR (6) AND RH HUB (11); CLAMP WITH 3× SHCS (15).\n"
  "5. SNAP RINGS (19) IN THE FOUR AXLE GROOVES LOCATE THE BEARINGS (12, 13) ALONG THE AXLE.\n"
  "6. FRAME TAB (9) FASTENS TO THE SUN CAGE (2) WITH 6× BHCS (16).\n"
  "FULL BILL OF MATERIALS WITH RAW STOCK AND PURCHASE SPECIFICATIONS: SHEET 5.")
json.dump({"commands": cmds}, open("batches/drawing_s5_bom.json", "w"), indent=1)
print(len(cmds))
