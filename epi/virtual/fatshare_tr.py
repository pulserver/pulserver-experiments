"""Shortest whole-coverage volume TR of the 2D protocols against SPAIR sharing (fat_inversion_shots k) and CHESS.

The sequence's own TR definition at TR=None, built as a time series (NFRAMES=2: every slice in one TR); the
volume TR over the whole slice stack (HCP 84 slices, lam2d 40, col2d 30). pypulseqpp from PYTHONPATH (PR 282).
"""
import json
import os
import sys

os.environ["NFRAMES"] = "2"
import allfx  # noqa: E402
import pypulseqpp  # noqa: E402

print("pypulseqpp", pypulseqpp.__file__, flush=True)
COVER = {"hcp": 84, "lam2d": 40, "col2d": 30}


def min_tr(name, pe_lr, fat):
    for k in ("PELR", "CHESS", "SPAIR_SHOTS"):
        os.environ.pop(k, None)
    os.environ.update(fat)
    p = dict(allfx.PROTOCOLS[name]); p.update(n_slices=COVER[name], slice_spacing=0.0, tr=None)
    if pe_lr or p.get("pe") == "LR":
        os.environ["PELR"] = "1"
    if allfx.pe_ap():
        p["fov_x"], p["fov_y"], p["n_x"], p["n_y"] = p["fov_y"], p["fov_x"], p["n_y"], p["n_x"]
    p.pop("pe", None)
    try:
        seq = allfx.epi_chain(p)[-1]
        return float(dict(seq.definitions)["TR"][0])
    except Exception as e:
        return f"refused: {str(e)[:120]}"


rows = []
for name, lr in (("hcp", False), ("hcp", True), ("lam2d", True), ("col2d", True)):
    label = name + (" L-R" if lr else " A-P") if name == "hcp" else name + " L-R"
    row = {"protocol": label, "CHESS 2 ppm": min_tr(name, lr, {"CHESS": "1"})}
    for k in range(1, 8):
        row[f"SPAIR k={k}"] = min_tr(name, lr, {"SPAIR_SHOTS": str(k)})
    print(json.dumps(row), flush=True)
    rows.append(row)
json.dump(rows, open(sys.argv[1], "w"), indent=1)
