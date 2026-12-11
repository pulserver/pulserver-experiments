# Like-for-like 2D against 3D, 11 Dec 2026

Every arm: allfx all effects ON (subject motion, respiration and cardiac field, GIRF, B1+ map, susceptibility field with the 2nd-order shim, fat, coils, thermal noise), 4 volumes, the last rendered against a GRE ideal of the same geometry at the same TE and TR; 12 VC GRAPPA (pulserver main + PR 474). 2D fat suppression CHESS 3 ppm; 3D the spectral-spatial excitation. One reference grey scale (the first column's GRE) per figure for the difference (x5) and the 10 % ghost window.

| protocol | coverage simulated | planes |
|---|---|---|
| HCP 2D 1.6 mm MB4 x R2 A-P | one band group (4 slices 33.6 mm apart) per arm: default group (DGN-33.6, DGN, +33.6, +67.2) and a group moved +10 mm | frontal from the moved group; deep grey and inferior from the default |
| 3D 2 mm | whole-brain slab 180 mm at SLAB_Z 18 | all three |
| lam2d 0.8 mm | one band group (2 slices 16 mm apart) per arm, three placements (deep grey, +10 mm, inferior) | inferior is outside lam2d's 32 mm coverage: repositioned |
| lam3d 0.8 mm | 32 mm slab on the deep grey nuclei (reaches +10 mm), and a slab moved to DGN-33.6 | inferior repositioned |
| col2d 0.5 mm | one band group (2 slices 15 mm apart) per arm, three placements | inferior outside the 30 mm coverage: repositioned |
| col32 0.5 mm | 25.6 mm slab on the deep grey nuclei (reaches +10 mm), and a slab moved to DGN-33.6 | inferior repositioned |

zoom_tiles.png: native pixels (zoomtiles.py, 48 mm tiles x4) of occipital cortex and both insulae at the deep grey nuclei, GRE | EPI, all six.

Flips (each arm's EPI and its GRE share it): HCP 45, 3D 2 mm 11, col2d 67, lam3d at the deep grey nuclei 15 (simulated before the
Ernst-angle presets of 11 Dec); lam2d 75, lam3d inferior 18, col32 16 (Ernst). col32's inferior slab: 3 volumes (4 do not fit the
A40's memory at that level). FOV guard margin 14 mm (the inferior head sits 14.8 mm from lam3d's read FOV edge). Every
column is scaled to its own GRE's brain 99th percentile (render_loo NORMCOL).
Inferior slabs (A40 memory): lam3d 3 volumes, pad 4 mm; col32 2 volumes, SLAB_PAD=0.002.


## 11 Dec rerun: Ernst flips, registered

Every arm now at the grey-matter Ernst flip of its TR (HCP 62, 3D 2 mm 13.5, lam2d 75, lam3d 18, col2d 79, col32 16); the arms first simulated at other flips (HCP, 3D 2 mm, col2d, lam3d at the deep grey nuclei) were simulated again. Before differencing, every EPI is rigidly registered onto its own GRE (bartorch.tools.register_affine, mutual information; affine_transform, cubic; render08.registered): a slab in 3D, a 2D stack slice by slice in plane. The difference row is therefore the residual after a rigid alignment: distortion, blur, ghosting and contrast, not bulk position. The zoom tiles use the same registration.
col32 frontal column: a slab centred on the frontal plane (CENTRE_Z 15 mm), 4 volumes, pad 4 mm.
