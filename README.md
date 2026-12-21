# Four-Qubit Transmon Chip

A small superconducting quantum processor layout, designed in
[Qiskit Metal](https://github.com/qiskit-community/qiskit-metal) and analysed with
scqubits, QuTiP and Qiskit.

![Chip layout](images/chip_layout.png)

| | |
|---|---|
| Die size | 9 mm x 6 mm |
| Qubits | 4 fixed-frequency transmons (`TransmonPocket`), f01 = 4.8 / 5.0 / 5.2 / 5.4 GHz (targets) |
| Connectivity | Linear chain Q1 - Q2 - Q3 - Q4, via 3 half-wave CPW buses (~11-12 GHz) |
| I/O | 4 wirebond launch pads, one drive/readout line per qubit |
| CPW | 10 um centre trace, 6 um gaps, on silicon |
| Output | [`chip/four_qubit_chip.gds`](chip/four_qubit_chip.gds), viewable in KLayout |

## Repository layout

```
chip/four_qubit_chip.py     Qiskit Metal layout -> GDS + layout images
chip/four_qubit_chip.gds    Exported layout (see docs/design.md for layers)
analysis/make_figures.py    Physics: wavefunctions, spectra, standing waves,
                            Rabi/Ramsey, GHZ on the chip's connectivity
docs/design.md              Design notes, choices and limitations
docs/qubit_parameters.md    Generated parameter table
docs/setup.md               How to install the two environments
images/                     All generated figures
```

## Quick start

See [docs/setup.md](docs/setup.md) for installation. Then:

```bash
# 1) Build the layout (GDS + chip images). Add nothing to also open the Metal GUI.
source ~/qmetal-env/bin/activate
cd chip && python four_qubit_chip.py --no-gui && cd ..

# 2) Physics figures and parameter table
source ~/quantum-env/bin/activate
python analysis/make_figures.py

# 3) Inspect the layout
klayout chip/four_qubit_chip.gds
```

## Figures

### Layout close-up
One transmon in its etched pocket: two capacitor pads joined by a Josephson
junction (red), three coupling pads, and the CPW lines leaving the pocket.

![Qubit close-up](images/chip_qubit_closeup.png)

### Transmon wavefunctions
The lowest four eigenstates of Q2 in the Josephson cosine potential. The
uneven level spacing (anharmonicity, about -285 MHz) is what lets |0> and |1>
be addressed as a qubit without leaking into |2>.

![Wavefunctions](images/transmon_wavefunctions.png)

### Charge dispersion
Energy levels versus offset charge. At E_J/E_C of about 55 (this design) the
levels are flat, so stray charge on the island barely shifts the qubit
frequency.

![Spectrum](images/transmon_spectrum.png)

### Standing waves on the coupling buses
Voltage profiles of the first three modes of each open-ended half-wave bus.
The qubits sit at the voltage antinodes (the ends), where coupling is
strongest.

![Resonator modes](images/resonator_modes.png)

### Rabi oscillations and Ramsey fringes
A driven qubit (QuTiP master equation with assumed T1 = 60 us, T2 = 40 us):
Rabi flopping sets the pi-pulse length, and Ramsey fringes decay with T2.

![Rabi and Ramsey](images/rabi_ramsey.png)

### A 4-qubit GHZ state on this chip
The GHZ circuit only needs nearest-neighbour CNOTs, so it maps onto the
chip's linear bus topology with no SWAP gates. Simulated with Qiskit Aer.

![GHZ](images/ghz_on_chip.png)

## Status and limitations

This is a learning/demo design, not a tape-out. The qubit frequencies are
Hamiltonian-level targets, and nothing has been extracted from the geometry by
electromagnetic simulation yet. See [docs/design.md](docs/design.md#limitations)
for what would be needed before fabrication.
