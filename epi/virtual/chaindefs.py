"""Definitions of every file of a 2D protocol's chain (SBRef against imaging train), design only."""
import os
import sys
os.environ.setdefault("NFRAMES", "3")
import allfx  # noqa: E402

name = sys.argv[1]
p = dict(allfx.PROTOCOLS[name])
if p.get("pe") == "LR":
    os.environ["PELR"] = "1"
if allfx.pe_ap():
    p["fov_x"], p["fov_y"], p["n_x"], p["n_y"] = p["fov_y"], p["fov_x"], p["n_y"], p["n_x"]
p.pop("pe", None)
for i, seq in enumerate(allfx.epi_chain(p)):
    d = dict(seq.definitions)
    keep = {k: v for k, v in d.items() if k not in ("PlotTRsize", "PlotTRstart", "GradientRasterTime", "BlockDurationRaster", "AdcRasterTime", "RadiofrequencyRasterTime")}
    print(i, f"{float(seq.duration()[0]):.3f} s", keep, flush=True)
    try:
        print("   TE", 1e3 * allfx.epi_te([seq]), "ms", flush=True)
    except Exception as e:
        print("   TE n/a", str(e)[:80], flush=True)
