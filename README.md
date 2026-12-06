# pulserver-experiments

Simulation harnesses for [Pulserver](https://github.com/pulserver/pulserver) acquisitions and reconstructions, run on
GitHub Actions. Everything numerical goes through [bartorch](https://github.com/mcencini/bartorch) and
[blochsim](https://github.com/pulserver/blochsim); sequences come from [pypulseqpp](https://github.com/pulserver/pypulseqpp).

| Path | Purpose |
|---|---|
| `coils/helmet.py` | Quasi-static Biot-Savart receive maps of an n-loop helmet array (`python coils/helmet.py 32 coils/helmet32.npz`) |
| `epi/cheap2d/` | Ideal check of a 2D SMS EPI protocol: one band group of BrainWeb through its encoding operator, solved by `EpiRecon` and by the textbook chain (split-slice GRAPPA, SPIRiT, POCS partial Fourier) |
| `epi/cheap2d/pattern.py` | Writes the lattice a protocol's sequence plays (`patterns/*.npz`) |
| `epi/cheap3d/` | Ideal check of a 3D segmented CAIPI EPI protocol through `EpiRecon` |
| `epi/cheap-request.txt` | Run requests: a push changing it runs `.github/workflows/epi-cheap.yml` |

The ideal checks remove B0, T2* along the train, ramps, odd/even phase, motion and fat: what is left against the fully
sampled image is unfolding, partial Fourier, compression and maps.
