# Design notes

## Architecture

The chip is a linear chain of four fixed-frequency transmons:

```
   bus12      bus23      bus34
Q1 ~~~~~~ Q2 ~~~~~~ Q3 ~~~~~~ Q4
|         |         |         |
ro1       ro2       ro3       ro4
|         |         |         |
LP1       LP2       LP3       LP4      (bottom edge, wirebond pads)
```

* **Qubits.** Qiskit Metal's `TransmonPocket` is two rectangular capacitor pads
  joined by a Josephson junction, sitting in a pocket etched out of the ground
  plane. Every qubit is rotated 90 degrees so its coupling pads point up (to the
  buses) and down (to readout).
* **Coupling buses.** Meandered coplanar waveguides whose two ends finish on
  capacitive coupling pads. That makes each one a half-wave (open-open)
  resonator. The voltage antinodes are at the ends, where the qubits sit.
  Lengths are 5.0, 5.2 and 5.4 mm, giving fundamentals of about 11.9, 11.4 and
  11.0 GHz. That is well above the qubits, so the buses mediate a dispersive
  qubit-qubit exchange coupling. The lengths are staggered so the buses don't
  hybridise with each other.
* **Drive/readout lines.** Each qubit's bottom coupling pad is wired through a
  meandered CPW to its own launch pad.
* **Planarity.** Every route sits in its own region: buses in the upper half,
  readout in the lower half. Nothing crosses, so the chip needs a single metal
  layer and no airbridges for signal crossings.

## Frequency plan

| Element | Frequency |
|---|---|
| Q1 / Q2 / Q3 / Q4 | 4.8 / 5.0 / 5.2 / 5.4 GHz |
| Anharmonicity | about -285 MHz (E_C = 250 MHz) |
| Buses | 11.0 - 11.9 GHz |

Neighbouring qubits are 200 MHz apart. That is less than the anharmonicity, so
the 0-1 transition of one qubit stays away from the 1-2 transition of its
neighbour. The full table is in [qubit_parameters.md](qubit_parameters.md).

## GDS layers

| Layer/datatype | Contents |
|---|---|
| 1/0 | Final ground-plane metal, with pockets and CPW gaps already cut out (cell `ground_main_1`) |
| 1/10 | Metal features: qubit pads, coupling pads, launch pads, centre traces |
| 1/11 | The etch shapes (pockets, CPW gaps) used to cut the ground plane, kept for reference |

For a single-layer metal mask, use **1/0 merged with 1/10**.

The Josephson junctions are written as simple line placeholders. Replace them
with your fab's junction cell (Manhattan or Dolan bridge) before fabrication.

## Limitations

These need doing before the layout is fabrication-ready:

1. **Electromagnetic extraction.** E_C, the coupling strengths g and the
   resonator frequencies are estimates. Run a capacitance-matrix (LOM) or
   eigenmode (EPR) analysis, for example with Ansys Q3D/HFSS through Qiskit
   Metal, or with the open-source Elmer/Palace. Then tune the pad sizes and
   junction E_J to hit the targets.
2. **Dispersive readout.** Here each qubit is wired to its launch pad through
   the coupling-pad capacitance. A production chip would give each qubit a
   quarter-wave readout resonator (around 6.5-7.5 GHz), each coupled to a
   shared feedline, ideally with a Purcell filter.
3. **Junctions.** These are placeholder geometry only (see above).
4. **Grounding.** Add airbridges/crossovers across the CPWs and a ground-plane
   cheese (flux-trapping holes) pattern. Qiskit Metal's GDS renderer can generate
   the cheese.
5. **Packaging.** The pad placement assumes wirebonding to a sample PCB on the
   bottom edge only. Adjust it to your sample holder.
6. **Coherence.** T1 and T2 in the simulations are assumed typical values, not
   predictions for this layout.
