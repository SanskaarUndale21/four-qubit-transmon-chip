"""
Small 4-qubit superconducting quantum chip, designed in Qiskit Metal.

Layout (9 mm x 6 mm die, superconducting film on silicon):
  * 4 transmon qubits (TransmonPocket) in a row: Q1 - Q2 - Q3 - Q4.
  * 3 meandered CPW coupling buses linking nearest neighbours (Q1-Q2, Q2-Q3,
    Q3-Q4), arching over the top half of the chip.
  * 4 drive/readout lines: each qubit's coupling pad is wired by a meandered
    CPW to its own wirebond launch pad on the bottom edge.
  * No line crosses another (a crossing would short on a single-layer chip).
  * Outputs: four_qubit_chip.gds (this folder) and ../images/chip_*.png

Run:
    source ~/qmetal-env/bin/activate
    cd chip
    python four_qubit_chip.py          # build, save PNGs + GDS, open the GUI
    python four_qubit_chip.py --no-gui # build and export only
"""
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon as MplPolygon

from qiskit_metal import designs, Dict
from qiskit_metal.qlibrary.qubits.transmon_pocket import TransmonPocket
from qiskit_metal.qlibrary.tlines.meandered import RouteMeander
from qiskit_metal.qlibrary.terminations.launchpad_wb import LaunchpadWirebond

OUT = Path(__file__).resolve().parent
IMG = OUT.parent / "images"
IMG.mkdir(exist_ok=True)

# ----------------------------------------------------------------------------
# Design and chip
# ----------------------------------------------------------------------------
design = designs.DesignPlanar()
design.overwrite_enabled = True
design.chips.main.size["size_x"] = "9mm"
design.chips.main.size["size_y"] = "6mm"
design.variables["cpw_width"] = "10um"
design.variables["cpw_gap"] = "6um"

# ----------------------------------------------------------------------------
# Qubits: 4 transmons in a row, rotated 90 deg so their pads point up/down.
#   pad a = top-left  (up)   -> bus to the qubit on the left
#   pad c = top-right (up)   -> bus to the qubit on the right
#   pad d = bottom-right (down) -> readout line to a launch pad
# ----------------------------------------------------------------------------
QX = [-3.0, -1.0, 1.0, 3.0]   # mm
QY = -0.3                     # mm
qubits = []
for i, x in enumerate(QX, start=1):
    p = {}
    if i > 1:
        p["a"] = dict(loc_W=+1, loc_H=+1)
    if i < 4:
        p["c"] = dict(loc_W=+1, loc_H=-1)
    p["d"] = dict(loc_W=-1, loc_H=-1)
    qubits.append(TransmonPocket(design, f"Q{i}", options=dict(
        pos_x=f"{x}mm", pos_y=f"{QY}mm", orientation="90", connection_pads=p)))

# ----------------------------------------------------------------------------
# Coupling buses (nearest neighbour). Both ends end on capacitive coupling
# pads, so each bus is a half-wave resonator: f ~ v / (2 L) ~ 11-12 GHz for
# 5.0-5.4 mm on silicon. Lengths are staggered so the buses don't hybridise.
# They arch over the top half of the chip, so nothing crosses the readout.
# ----------------------------------------------------------------------------
for i, length in zip(range(1, 4), ["5.0mm", "5.2mm", "5.4mm"]):
    RouteMeander(design, f"bus{i}{i+1}", options=Dict(
        total_length=length, fillet="90um",
        lead=Dict(start_straight="0.5mm", end_straight="0.5mm"),
        meander=Dict(spacing="150um", asymmetry="0um"),
        pin_inputs=Dict(start_pin=Dict(component=f"Q{i}", pin="c"),
                        end_pin=Dict(component=f"Q{i+1}", pin="a")),
    ))

# ----------------------------------------------------------------------------
# Drive/readout: qubit pad d -> meandered CPW -> wirebond launch pad.
# The qubit sees the line through its coupling-pad capacitance. (A production
# chip would use quarter-wave readout resonators on a shared feedline instead;
# see docs/design.md.)
# ----------------------------------------------------------------------------
for i, (x, length) in enumerate(zip(QX, ["4.0mm", "4.15mm", "4.3mm", "4.45mm"]), 1):
    LaunchpadWirebond(design, f"LP{i}", options=dict(
        pos_x=f"{x + 0.6}mm", pos_y="-2.65mm", orientation="90",
        pad_width="200um", pad_height="200um", lead_length="50um"))
    RouteMeander(design, f"ro{i}", options=Dict(
        total_length=length, fillet="90um",
        lead=Dict(start_straight="0.3mm", end_straight="0.3mm"),
        meander=Dict(spacing="150um"),
        pin_inputs=Dict(start_pin=Dict(component=f"LP{i}", pin="tie"),
                        end_pin=Dict(component=f"Q{i}", pin="d")),
    ))

design.rebuild()

# ----------------------------------------------------------------------------
# Export GDS (fab-ready layout file, open it in KLayout)
# ----------------------------------------------------------------------------
gds = design.renderers.gds
gds.options["no_cheese"]["view_in_file"] = {"main": {1: False}}
gds.options["cheese"]["view_in_file"] = {"main": {1: False}}
gds.export_to_gds(str(OUT / "four_qubit_chip.gds"))

# ----------------------------------------------------------------------------
# Picture of the layout (metal in gold, etched gaps in dark)
# ----------------------------------------------------------------------------
def draw(ax, geom, **kw):
    gs = getattr(geom, "geoms", [geom])
    for g in gs:
        if g.geom_type == "Polygon":
            ax.add_patch(MplPolygon(list(g.exterior.coords), closed=True, **kw))

fig, ax = plt.subplots(figsize=(13, 8.7))
ax.set_facecolor("#d9c27a")  # ground plane metal
ETCH, METAL = "#1d2733", "#d9c27a"

def shapes(table):
    for _, row in design.qgeometry.tables[table].iterrows():
        g = row["geometry"]
        if table != "poly":
            w = max(float(row["width"]), 0.004)
            g = g.buffer(w / 2, cap_style=2, join_style=2)
        yield bool(row["subtract"]), g

# 1) etched regions (pockets, CPW gaps), 2) metal on top (pads, centre traces)
for want_subtract, color in [(True, ETCH), (False, METAL)]:
    for table in ("poly", "path"):
        for sub, g in shapes(table):
            if sub == want_subtract:
                draw(ax, g, facecolor=color, edgecolor="none")
# 3) Josephson junctions
for _, g in shapes("junction"):
    draw(ax, g.buffer(0.006), facecolor="#e0413a", edgecolor="none")

for name, comp in design.components.items():
    if name.startswith(("Q", "LP")):
        x, y = comp.options.pos_x, comp.options.pos_y
        x, y = design.parse_value(x), design.parse_value(y)
        ax.annotate(name, (x, y), xytext=(0, -62) if name.startswith("Q") else (0, 18), textcoords="offset points",
                    ha="center", va="center", fontsize=12, weight="bold",
                    color="white" if name.startswith("Q") else "black",
                    bbox=dict(boxstyle="round,pad=0.2", fc="#00000088", ec="none")
                    if name.startswith("Q") else None)

ax.set_xlim(-4.5, 4.5)
ax.set_ylim(-3.0, 3.0)
ax.set_aspect("equal")
ax.set_xlabel("x (mm)")
ax.set_ylabel("y (mm)")
ax.set_title("4-qubit transmon chip  (9 mm x 6 mm)  -  dark = etched gaps, "
             "gold = superconductor, red = Josephson junctions")
fig.tight_layout()
fig.savefig(IMG / "chip_layout.png", dpi=130)
print("Saved", IMG / "chip_layout.png")

# Close-up of one qubit (Q2) and the start of its buses and readout line
ax.set_xlim(-1.9, -0.1)
ax.set_ylim(-1.5, 0.9)
ax.set_title("Close-up: transmon Q2 in its pocket, with coupling pads, "
             "bus arches and readout line")
fig.savefig(IMG / "chip_qubit_closeup.png", dpi=150)
print("Saved", IMG / "chip_qubit_closeup.png")
print("Saved", OUT / "four_qubit_chip.gds")

if "--no-gui" not in sys.argv:
    from qiskit_metal import MetalGUI
    gui = MetalGUI(design)
    gui.rebuild()
    gui.autoscale()
    gui.main_window.show()
    gui.qApp.exec_()
