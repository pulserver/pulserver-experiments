"""Flat layered cortical ribbon for the col32 laminar test, as a tissue override inside a box (harness; LAMEMBED's 0.5 mm
split is the lattice). Depth runs along physical x (R-L, the logical phase-encode axis under ROT=1), CSF on the outer side
(larger |x|): 3 atom planes of CSF, 6 GM layers, 3 of WM, each plane 0.5 mm; the box spans y (A-P) and z as given. Every
atom keeps its position and its frequency (the susceptibility field stays as BrainWeb's); density, T1, T2 and T2' are set
per plane. GM T2* 33 ms (T2 50 ms), layers dR2* from RIBBON_DR (default 0,-0.5,-1,-1,-0.5,0 s^-1: BOLD-like, middle
layers); CSF T2 1 s, T2* 250 ms; WM T2 46 ms, T2* 26 ms (lam.py's 7T values). Density per plane = the median density of the
replaced brain atoms times PD / 0.8 (PD CSF 1, GM 0.8, WM 0.69)."""
import dataclasses, os
import numpy as np

CSF, GM, WM = (4.4, 1.0, 0.25, 1.0), (1.9, 0.050, 0.033, 0.8), (1.2, 0.046, 0.026, 0.69)   # T1, T2, T2*, PD

def planes(dr):
    """(T1, T2, T2', PD) of the 12 planes from the outer (CSF) side inwards."""
    t = lambda t1, t2, r2s, pd: (t1, t2, 1.0 / max(r2s - 1.0 / t2, 1e-3), pd)
    return [t(CSF[0], CSF[1], 1 / CSF[2], CSF[3])] * 3 + [t(GM[0], GM[1], 1 / GM[2] + d, GM[3]) for d in dr] + [t(WM[0], WM[1], 1 / WM[2], WM[3])] * 3

def override(tissue, x_outer, y_range, z_range, dr=None):
    """``tissue`` with the 12 x-planes from ``x_outer`` (m) inwards, within ``y_range`` and ``z_range``, set to the ribbon; returns (tissue, info)."""
    dr = [float(v) for v in (dr or os.environ.get("RIBBON_DR", "0,-0.5,-1,-1,-0.5,0")).split(",")] if not isinstance(dr, list) else dr
    p = np.asarray(tissue.positions); sign = 1.0 if x_outer > 0 else -1.0
    xs = np.unique(np.round(p[:, 0], 6)); xs = xs[(sign * xs <= sign * x_outer + 1e-9)]; xs = xs[np.argsort(-sign * xs)][:12]   # 12 planes inwards
    inbox = (p[:, 1] >= y_range[0]) & (p[:, 1] <= y_range[1]) & (p[:, 2] >= z_range[0]) & (p[:, 2] <= z_range[1])
    fields = {k: np.array(getattr(tissue, k), dtype=float, copy=True) for k in ("density", "t1", "t2", "t2_prime")}
    rows = planes(dr); ref = fields["density"][inbox & np.isin(np.round(p[:, 0], 6), xs[3:9]) & (fields["density"] > 0)]
    unit = float(np.median(ref)) / GM[3]
    for i, x in enumerate(xs):
        at = inbox & (np.round(p[:, 0], 6) == x); t1, t2, t2p, pd = rows[i]
        # one atom per lattice point: the split BrainWeb holds several tissue atoms per point; keep the first, zero the rest
        idx = np.flatnonzero(at); _, first = np.unique(np.round(p[idx], 6), axis=0, return_index=True); keep = np.zeros(len(idx), bool); keep[first] = True
        fields["density"][idx] = np.where(keep, unit * pd, 0.0); fields["t1"][idx] = t1; fields["t2"][idx] = t2; fields["t2_prime"][idx] = t2p
    info = dict(planes_x_mm=(xs * 1e3).round(3).tolist(), atoms=int(sum(np.sum(inbox & (np.round(p[:, 0], 6) == x)) for x in xs)), unit=unit, dr=dr)
    return dataclasses.replace(tissue, **fields), info
