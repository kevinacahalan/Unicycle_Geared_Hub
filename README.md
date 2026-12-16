# Unicycle Geared Hub

**Designed by Greg Harper.** This is his epicyclic (planetary) geared unicycle
hub: one turn of the pedals turns the wheel 1.5 times. The design, drawings and
photos are all his, from [his website](http://staff.washington.edu/gharper/).
This repository keeps a copy of his material and adds a 3D CAD model rebuilt
from his drawings.

<p align="center">
  <img src="greg-harper/photos/hubshot.jpg" width="49%" alt="Greg Harper's finished geared hub, machined aluminium with the axle and bearings showing">
  <img src="images/hub-render.png" width="49%" alt="Render of the CAD model of the same hub">
</p>
<p align="center"><sub>Left: the hub Greg built (photo by Greg and Karen Harper). Right: the CAD model in this repository.</sub></p>

## The design

On a normal unicycle the pedals are fixed to the wheel, so the wheel's size sets
the speed. Greg wanted a higher gear without a bigger wheel. In his words, the
hub was built to "gear up the wheel revolution to crank revolution ratio".
The ratio is 1.5:1, so each turn of the cranks turns the wheel one and a half
times.

With the hub in a 24″ wheel, the unicycle rides like a 36″: the same speed and
pedalling effort, with a smaller and nimbler wheel. Greg set a few rules for the design:

- The axle has to run all the way through the hub, with the drive built into it.
- The ratio has to be greater than one.
- The hub has to be as compact as possible.
- It has to use stock gears and bearings.

The prototype took about 64 hours of machining. It was shown at NAUCC 2002 and
UNICON 11 in the Snoqualmie Valley in the summer of 2002, where riders of 24″
and 36″ unicycles tried it. Greg reported that the reaction torque on the frame
and seat was "insignificant enough to be unnoticeable".

<p align="center">
  <img src="greg-harper/photos/BSLeft.jpeg" height="230" alt="A unicycle with the geared hub in its wheel">
  <img src="greg-harper/photos/Lock29.jpeg" height="230" alt="Close-up of the frame tab bolted to the fork">
  <img src="greg-harper/photos/ghubf.jpeg" height="230" alt="Greg Harper holding the finished hub">
</p>
<p align="center"><sub>The hub in a unicycle, the frame tab that holds the sun gear still, and Greg with the hub. Photos from Greg Harper's website.</sub></p>

## How it works

The hub is a planetary gearset made from three stock module 1 steel spur gears
from QTC (Quality Transmission Components), each modified on the lathe:

| Gear | QTC part | Teeth | Job |
|---|---|---|---|
| Sun | SS1-30 | 30 | Held still. It is welded to the sun cage, and the frame tab bolts that to the fork. |
| Planets (×5) | SS1-15 | 15 | Ride on bronze bushings on pins in the planet cage. |
| Ring | SI1-60 | 60 (internal) | Clamped between the two hub halves by three cap screws and three dowels, so it turns the wheel. |

The cranks fit the ends of the axle, and the planet cage is pressed onto the
axle, so **the pedals drive the planet cage**. With the sun held still, the
planets roll around it, and their outer teeth push the ring gear, and with it
the hub shell and spokes, ahead faster than the cage.

```mermaid
flowchart LR
    pedals["Pedals and cranks"] --> axle["Axle and planet cage<br/>1 turn"]
    axle --> planets["5 planet gears<br/>15 teeth"]
    planets --> ring["Ring gear, 60 teeth<br/>in the hub shell<br/>1.5 turns"]
    ring --> wheel["Spokes and wheel"]
    fork["Fork"] --> tab["Frame tab"] --> sun["Sun gear, 30 teeth<br/>held still"]
    sun -.-|planets roll around it| planets
```

With the sun fixed and the planet cage as the input, the ring turns

$$\frac{\omega_\text{ring}}{\omega_\text{cage}} = 1 + \frac{Z_\text{sun}}{Z_\text{ring}} = 1 + \frac{30}{60} = 1.5$$

times for each turn of the pedals. Each planet spins twice on its own pin per
turn of the cage (30 / 15), so it makes three turns in all.

<p align="center">
  <img src="images/gear-train.gif" width="49%" alt="Animation of one full pedal turn: the orange sun gear stays still, the five teal planets orbit it, and the blue ring gear turns one and a half times">
  <img src="images/gear-train.png" width="49%" alt="Section through the gear plane: orange sun gear, five teal planet gears in the planet cage, blue ring gear">
</p>
<p align="center"><sub>Left: one full pedal turn, seen from the right with the right hub half, frame tab, sun cage and planet cage taken away. The sun (orange) stays still, the planets (teal) go once around it, and the ring (blue) turns 1.5 times. Right: a cut through the gear plane, seen from the left, with the planet cage between the planets.</sub></p>

### Inside the hub

<p align="center">
  <img src="images/hub-cutaway.png" width="85%" alt="Cutaway render of the hub through the axle, showing the bearings, planet cage, gears, hub halves and frame tab">
</p>

Starting from the left end of the axle:

- A 6203 bearing carries the left fork, and another carries the left hub half.
- The planet cage, pressed onto the axle, holds the five planets on dowel pins.
- The sun gear and its cage sit on two 6003 bearings, and a large 6908 bearing
  carries the right hub half on the sun cage.
- The frame tab is screwed to the sun cage on the outside and reaches up to the fork.
- A third 6203 bearing carries the right fork.

The hub halves are aluminium, bolted together through the ring gear with three
¼-20 cap screws, with three dowels to line them up. The spokes go through 18
holes in each flange.

## Parts

19 different parts, 55 pieces in all:

| | Parts |
|---|---|
| **Machined** | Axle, sun gear and bearing cage, planet cage, 5 bronze bushings, 10 bronze thrust washers, frame tab, left and right hub halves |
| **Bought, then modified** | QTC SI1-60 ring gear, 5 × SS1-15 planet gears, SS1-30 sun gear |
| **Bought** | 3 × 6203, 2 × 6003 and 1 × 6908 bearings, 3 × ¼-20 cap screws, 6 × 8-32 button screws, 5 planet pins, 3 hub dowels, 4 × 17 mm snap rings |

The full list, with stock sizes and purchase specifications, is on
[sheet 5 of the drawing](exports/drawings/D1000-sheet5.png) and in
[`D1000-BOM.csv`](exports/drawings/D1000-BOM.csv).

## The CAD model

The model follows Greg's D1000 drawing set (revision 3, "new 5 planet cage",
March 2002). The units are inches on the drawings and millimetres in the model.
The gears are rigged to turn: driving the **Crank** joint turns the wheel 1.5×
and spins each planet, as on the real hub.

It is a SolidCraft 0.62 linked design. To look at it,
open [`cad/Unicycle_Geared_Hub.scasm`](cad/Unicycle_Geared_Hub.scasm); the
five-sheet drawing is saved inside it, under Drawings. Each part is its own
file in [`cad/parts/`](cad/parts/), used as many times as the hub needs it, so
changing a part changes every copy and the drawing with it.

[`exports/Unicycle_Geared_Hub.sc`](exports/Unicycle_Geared_Hub.sc) is a
**generated** copy of the whole design in one SolidCraft file (every part, the
joints and the drawing), packaged from the `.scasm` for SolidCraft Workshop,
which takes single files. It is not the source: changes are made in the `.scasm`
and its parts, and the `.sc` is regenerated from them. You can open the `.sc`
and work from it, but edits there won't come back to this repository, so start
from the `.scasm` if you can.

You do not need SolidCraft for the exports:

- [`exports/Unicycle_Geared_Hub.step`](exports/Unicycle_Geared_Hub.step): the
  whole assembly as STEP, for any other CAD program.
- [`exports/drawings/D1000.pdf`](exports/drawings/D1000.pdf): the five drawing
  sheets, also as PNGs below.

| Sheet | Contents |
|---|---|
| [1](exports/drawings/D1000-sheet1.png) | Assembly: section A-A, end view, section B-B, gears in mesh, parts list, assembly notes |
| [2](exports/drawings/D1000-sheet2.png) | Axle, sun gear and bearing cage, planet cage, bushing, washer |
| [3](exports/drawings/D1000-sheet3.png) | The three modified gears and the frame tab |
| [4](exports/drawings/D1000-sheet4.png) | Left and right hub halves |
| [5](exports/drawings/D1000-sheet5.png) | Bill of materials: what to machine, what to buy and modify, what to buy |

[![Sheet 1 of the drawing: the assembly](exports/drawings/D1000-sheet1.png)](exports/drawings/D1000-sheet1.png)

To see SolidCraft files as text in `git diff`, run this once per computer
(the [`.gitattributes`](.gitattributes) file does the rest):

```sh
git config --global diff.solidcraft.textconv "solidcraft-cli textconv"
```

## Greg Harper's original drawings and photos

These are copied from his site in case it goes offline. The folder
[`greg-harper/`](greg-harper/) lists every file and the page each came from.

<p align="center">
  <a href="greg-harper/drawings/epicyc01.jpg"><img src="greg-harper/drawings/epicyc01.jpg" width="49%" alt="Greg Harper's D1000 sheet 1: assembly and parts list"></a>
  <a href="greg-harper/drawings/ep6cr.jpg"><img src="greg-harper/drawings/ep6cr.jpg" width="49%" alt="Greg Harper's colour cross-section of the final design"></a>
</p>
<p align="center">
  <a href="greg-harper/drawings/epicyc02.jpg"><img src="greg-harper/drawings/epicyc02.jpg" width="32%" alt="Greg Harper's D1000 sheet 2"></a>
  <a href="greg-harper/drawings/epicyc03.jpg"><img src="greg-harper/drawings/epicyc03.jpg" width="32%" alt="Greg Harper's D1000 sheet 3"></a>
  <a href="greg-harper/drawings/epicyc04.jpg"><img src="greg-harper/drawings/epicyc04.jpg" width="32%" alt="Greg Harper's D1000 sheet 4"></a>
</p>
<p align="center">
  <img src="greg-harper/photos/hubrfa.jpeg" width="32%" alt="The assembled hub from the right">
  <img src="greg-harper/photos/hublfa.jpeg" width="32%" alt="The assembled hub from the left">
  <img src="greg-harper/photos/hubsf.jpeg" width="32%" alt="Side view of the assembled hub">
</p>

## Repository layout

```text
README.md
LICENSE                      CC0 1.0 (public domain)
cad/                         SolidCraft model
  Unicycle_Geared_Hub.scasm    the assembly and its drawing (open this)
  parts/                       one .scprt file per part
exports/                     generated files; don't edit these
  Unicycle_Geared_Hub.step     3D model
  Unicycle_Geared_Hub.sc       one-file copy for SolidCraft Workshop
  drawings/                    D1000.pdf, a PNG per sheet, bill of materials
images/                      pictures for this README, rendered from the model
greg-harper/                 Greg Harper's original drawings and photos
```

## Credits

The geared hub is **Greg Harper's design**, and his drawings and photos are
what made the CAD model possible. The original material is from his website,
[staff.washington.edu/gharper](http://staff.washington.edu/gharper/).
The hub photos are by Greg and Karen Harper.

Greg made his drawings public over 20 years ago so that anyone could use them,
change the design, build it or put it into production. In December 2026 he gave
permission for this model to be shared, under whatever licence suits it.

## Licence

Everything in this repository, including Greg Harper's original drawings and
photos in [`greg-harper/`](greg-harper/), is dedicated to the public domain
under [CC0 1.0 Universal](LICENSE). Anyone may use, change, share, build and
sell it, for any purpose, without asking. Greg made his drawings public so that
anyone could do exactly that. Credit is not required, but please name Greg
Harper as the hub's designer.
