# Setup

Tested on Ubuntu 22.04 with Python 3.10. Qiskit Metal pins old library versions
that clash with current Qiskit, so the project uses **two virtual environments**.

## 1. System packages

```bash
sudo apt-get install -y python3-venv python3-dev build-essential \
    libgl1 libxrender1 libxcursor1 libxft2 libxinerama1 klayout
```

## 2. Layout environment (Qiskit Metal)

```bash
python3 -m venv ~/qmetal-env
source ~/qmetal-env/bin/activate
pip install -U pip setuptools wheel
# pyaedt 0.6.46 (required by Qiskit Metal) only builds with isolation off:
pip install --no-build-isolation pyaedt==0.6.46
pip install -r requirements-chip.txt
```

## 3. Simulation environment

```bash
python3 -m venv ~/quantum-env
source ~/quantum-env/bin/activate
pip install -U pip
pip install -r requirements-sim.txt
```

## Notes

* On a headless machine, prefix commands with `QT_QPA_PLATFORM=offscreen`.
* On GNOME Wayland, Qiskit Metal prints a Qt warning ("Ignoring
  XDG_SESSION_TYPE=wayland"). It's harmless: the GUI runs through XWayland.
* The `check_lengths ... short segments` warnings come from fillet checks on
  short meander segments. The geometry is still valid.
