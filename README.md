# pulserver-experiments

Simulation studies for [Pulserver](https://github.com/pulserver/pulserver)
acquisitions and reconstruction. The numerical work uses
[BARTorch](https://github.com/pulserver/bartorch) and
[BlochSim](https://github.com/pulserver/blochsim); sequence designs use
[pypulseqpp](https://github.com/pulserver/pypulseqpp).

This repository contains research harnesses and recorded acquisition patterns.
It is not an installable plugin package. Dependency versions and source overlays
are selected by the workflow for each study.

## Studies

| Path | Purpose |
| --- | --- |
| `coils/helmet.py` | Generic loop-array receive-field approximation |
| `epi/cheap2d/` | Ideal 2D SMS EPI encoding, unfolding and partial-Fourier checks |
| `epi/cheap2d/pattern.py` | Acquisition-lattice export |
| `epi/cheap3d/` | Ideal 3D segmented CAIPI EPI checks |
| `epi/virtual/` | Virtual EPI scans with selected physical effects |
| `epi/cheap-request.txt` | Run matrix consumed by GitHub Actions |

The ideal studies omit off-resonance, T2* decay during the train, ramps,
odd/even phase errors, motion and fat. They isolate encoding, unfolding,
partial Fourier, coil compression and sensitivity estimation.

## Running a study

Inspect [.github/workflows/epi-cheap.yml](.github/workflows/epi-cheap.yml)
for the Python environment, dependency versions and command syntax. Edit
[epi/cheap-request.txt](epi/cheap-request.txt) to select runs; a push changing
that file starts the workflow. It can also be started through GitHub Actions.

Each request runs as a separate job and uploads its figures and arrays as an
Actions artifact. See [epi/virtual/README.md](epi/virtual/README.md) for the
virtual EPI studies. Phantom data may need downloading; the full studies can
take substantial time and memory.

## Interpretation

An ideal encoding check establishes only the properties of that model.
Virtual scans add selected effects; they do not establish scanner performance.
Record the dependency versions and source references with each result so that
the study can be reproduced.

Contributions must follow [AGENTS.md](AGENTS.md), including the use of the
shared numerical libraries and the restrictions on committed study material.
