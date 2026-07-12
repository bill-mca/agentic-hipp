#!/usr/bin/env python
"""Derive a camera's canonical fiducial geometry from converged detections.

Stage A of image restitution (docs/image-restitution-spec.md). The camera's
mark layout is physically fixed; every good detection is a noisy, translated,
rotated, scaled observation of it. Frames are similarity-aligned to a common
reference by generalized Procrustes (scale normalization is what lets CAC80's
two scan-scale regimes coexist), each canonical mark is the per-mark median
across aligned frames (MAD reported as the spread diagnostic), and the result
is expressed in pixels of the restitution output frame: an out_dim x out_dim
canvas with the principal point at the exact centre ((out_dim-1)/2, ...).

Usage: hap-canonical <restitution.json>
Reads "detections_csv" (plus qc/FLAGGED_FRAMES.txt beside it, overridable via
"flagged_frames"), "exclude_frames", optional "out_dim" / "margin" / "film".
Writes the config's "canonical" path (canonical_coordinates.json).
"""
import argparse
import datetime
import json
import os
import subprocess
import sys

import numpy as np
import pandas as pd

from hap.fiducials import CORNER_LABELS, MIDSIDE_LABELS


def present_labels(df):
    """Return the ordered list of mark labels that have coordinates in df."""
    return [l for l in CORNER_LABELS + MIDSIDE_LABELS if f"{l}_y" in df.columns]


def parse_flagged(path):
    """Read a detection-stage FLAGGED_FRAMES.txt into {fileName: reason}.

    Entry lines look like 'REVIEW  CAC88_frame5091.tif  —  REVIEW: ...';
    header/summary lines don't start with a status word and are skipped.
    """
    flags = {}
    if not path or not os.path.exists(path):
        return flags
    for line in open(path):
        parts = line.split()
        if len(parts) >= 2 and parts[0] in ("REVIEW", "WEAK"):
            flags[parts[1]] = " ".join(parts[2:]).lstrip("— ").strip() or parts[0]
    return flags


def fit_similarity(src, dst):
    """Least-squares similarity transform src -> dst (both (N,2) arrays).

    Returns (s, R, t) such that dst ~ s * src @ R.T + t (Umeyama closed form,
    reflection excluded).
    """
    mu_s = src.mean(axis=0)
    mu_d = dst.mean(axis=0)
    sc = src - mu_s
    dc = dst - mu_d
    cov = dc.T @ sc / len(src)
    U, S, Vt = np.linalg.svd(cov)
    d = np.sign(np.linalg.det(U @ Vt))
    R = U @ np.diag([1.0, d]) @ Vt
    var_s = (sc ** 2).sum() / len(src)
    s = (S[0] + d * S[1]) / var_s
    t = mu_d - s * (R @ mu_s)
    return s, R, t


def apply_sim(pts, s, R, t):
    return s * pts @ R.T + t


# Fiducial edges that must be axis-aligned in the output frame: the first list
# should run horizontally (+x), the second vertically (+y, image-down). Any
# edge whose two marks are both present contributes to the tilt estimate, so
# this works for 8-mark, corner-only and midside-only layouts alike.
_HORIZONTAL_EDGES = [("corner_tl", "corner_tr"), ("corner_bl", "corner_br"),
                     ("midside_left", "midside_right")]
_VERTICAL_EDGES = [("corner_tl", "corner_bl"), ("corner_tr", "corner_br"),
                   ("midside_top", "midside_bottom")]


def axis_align_angle(rel, labels):
    """Tilt (radians) of the canonical layout from square-to-the-pixel-axes.

    The Procrustes reference inherits an arbitrary absolute orientation from
    its seed frame, so the consensus layout sits at a fixed rotation relative
    to the output pixel grid. Estimate that rotation from every available
    fiducial edge (horizontal edges should read angle 0, vertical edges 90),
    averaged. Rotating ``rel`` by ``-angle`` about the PP makes the fiducial
    rectangle square to the image boundary; the PP is the rotation centre so
    it stays put. Returns 0.0 when no edge pair is available.
    """
    idx = {l: i for i, l in enumerate(labels)}

    def edge(a, b):
        if a in idx and b in idx:
            v = rel[idx[b]] - rel[idx[a]]          # (dy, dx)
            if not np.isnan(v).any():
                return v
        return None

    tilts = []
    for a, b in _HORIZONTAL_EDGES:
        v = edge(a, b)
        if v is not None:
            tilts.append(np.arctan2(v[0], v[1]))            # ideal 0
    for a, b in _VERTICAL_EDGES:
        v = edge(a, b)
        if v is not None:
            tilts.append(np.arctan2(v[0], v[1]) - np.pi / 2)  # ideal 0
    if not tilts:
        return 0.0
    tilts = (np.array(tilts) + np.pi) % (2 * np.pi) - np.pi   # wrap near 0
    return float(np.mean(tilts))


def procrustes_align(coords, max_iter=50, tol=1e-4):
    """Generalized Procrustes over coords (n_frames, n_marks, 2), NaN = missing.

    Each frame is similarity-aligned to an evolving reference (the per-mark
    nanmedian of the aligned stack). The reference scale is pinned each
    iteration so the median fitted frame scale is 1 — i.e. the reference lives
    in "median frame" pixels and warps are near scale-1.

    Returns (aligned, transforms, ref): aligned same shape as coords,
    transforms a list of per-frame (s, R, t), ref (n_marks, 2).
    """
    n_frames = coords.shape[0]
    valid = ~np.isnan(coords[..., 0])
    ref = coords[int(np.argmax(valid.sum(axis=1)))].copy()

    def align_all(ref):
        aligned = np.full_like(coords, np.nan)
        transforms = []
        for f in range(n_frames):
            m = valid[f] & ~np.isnan(ref[:, 0])
            s, R, t = fit_similarity(coords[f][m], ref[m])
            aligned[f][valid[f]] = apply_sim(coords[f][valid[f]], s, R, t)
            transforms.append((s, R, t))
        return aligned, transforms

    for _ in range(max_iter):
        aligned, transforms = align_all(ref)
        new_ref = np.nanmedian(aligned, axis=0)
        new_ref /= np.median([s for s, _, _ in transforms])
        delta = np.nanmax(np.abs(new_ref - ref))
        ref = new_ref
        if delta < tol:
            break
    aligned, transforms = align_all(ref)
    return aligned, transforms, ref


def main():
    ap = argparse.ArgumentParser(
        description="Derive canonical fiducial geometry (restitution Stage A)")
    ap.add_argument("config", help="restitution.json for the cohort")
    args = ap.parse_args()
    cfg = json.load(open(args.config))

    csv_path = cfg["detections_csv"]
    df = pd.read_csv(csv_path)
    cohort_dir = os.path.dirname(csv_path)
    film = cfg.get("film") or os.path.basename(cohort_dir.rstrip("/"))
    labels = present_labels(df)

    # frame selection: drop config excludes, detection-stage flags, and any
    # frame with too few marks to constrain a similarity fit
    flagged = parse_flagged(cfg.get(
        "flagged_frames", os.path.join(cohort_dir, "qc", "FLAGGED_FRAMES.txt")))
    excluded = {}
    for fn in df.fileName:
        if fn in cfg.get("exclude_frames", []):
            excluded[fn] = "config exclude_frames"
        elif fn in flagged:
            excluded[fn] = f"detection flag: {flagged[fn]}"
    use = df[~df.fileName.isin(excluded)].reset_index(drop=True)

    coords = np.empty((len(use), len(labels), 2))
    for j, lab in enumerate(labels):
        coords[:, j, 0] = use[f"{lab}_y"]
        coords[:, j, 1] = use[f"{lab}_x"]
    n_valid = (~np.isnan(coords[..., 0])).sum(axis=1)
    for i in np.where(n_valid < 3)[0]:
        excluded[use.fileName[i]] = f"only {n_valid[i]} valid marks (<3)"
    keep = n_valid >= 3
    use, coords = use[keep].reset_index(drop=True), coords[keep]
    if len(use) < 2:
        sys.exit(f"hap-canonical: only {len(use)} usable frames after "
                 "exclusions; need >=2 for cross-frame aggregation")

    # take marks relative to each frame's detected principal point, then GPA
    pp = use[["pp_y", "pp_x"]].to_numpy()
    aligned, transforms, ref = procrustes_align(coords - pp[:, None, :])

    # canonical PP = median of the frame origins (each frame's PP) in
    # reference space; the transform of the origin is just t
    pp_ref = np.median(np.stack([t for _, _, t in transforms]), axis=0)
    rel = ref - pp_ref
    mad = np.nanmedian(np.linalg.norm(aligned - ref, axis=2), axis=0)

    # square the layout to the pixel axes: de-rotate about the PP (the origin
    # of rel) so the fiducial edges are horizontal/vertical. MAD above is a
    # residual norm and is rotation-invariant, so it is unaffected.
    align_deg = 0.0
    if cfg.get("align_axes", True):
        theta = axis_align_angle(rel, labels)
        c, s = np.cos(theta), np.sin(theta)
        rel = rel @ np.array([[c, s], [-s, c]])   # rotate each (y,x) by -theta
        align_deg = float(np.degrees(theta))

    # box size: from the de-rotated layout so the crop is square and tight.
    # "margin" is the padding (px) beyond the outermost mark on every side;
    # per-camera box sizing is TODO (see ops/backlog.md).
    margin = cfg.get("margin", 150)
    out_dim = cfg.get("out_dim") or int(
        np.ceil((np.nanmax(np.abs(rel)) + margin) * 2 / 16) * 16)
    centre = (out_dim - 1) / 2.0
    marks_out = rel + centre

    try:
        git = subprocess.run(["git", "rev-parse", "--short", "HEAD"],
                             capture_output=True, text=True,
                             cwd=os.path.dirname(os.path.abspath(args.config))
                             ).stdout.strip() or None
    except OSError:
        git = None
    out = {
        "film": film,
        "out_dim": out_dim,
        "principal_point": [centre, centre],
        "marks": {lab: [round(float(y), 3), round(float(x), 3)]
                  for lab, (y, x) in zip(labels, marks_out)},
        "mark_mad_px": {lab: round(float(m), 3) for lab, m in zip(labels, mad)},
        "n_frames_used": int(len(use)),
        "excluded_frames": sorted(excluded),
        "derived": {
            "date": datetime.date.today().isoformat(),
            "detections_csv": csv_path,
            "git": git,
            "margin_px": margin,
            "axis_align_deg": round(align_deg, 4),
            "frame_scales": {fn: round(float(s), 6) for fn, (s, _, _)
                             in zip(use.fileName, transforms)},
        },
    }
    canon_path = cfg["canonical"]
    os.makedirs(os.path.dirname(canon_path) or ".", exist_ok=True)
    with open(canon_path, "w") as f:
        json.dump(out, f, indent=2)

    print(f"{film}: {len(use)} frames used, {len(excluded)} excluded")
    for fn, why in sorted(excluded.items()):
        print(f"  excluded {fn}  —  {why}")
    scales = np.array([s for s, _, _ in transforms])
    print(f"frame scale spread: {scales.min():.6f}–{scales.max():.6f} "
          f"(median {np.median(scales):.6f})")
    print(f"axis-align: de-rotated layout by {align_deg:+.4f} deg "
          f"({'off' if not cfg.get('align_axes', True) else 'on'})")
    print(f"out_dim {out_dim}, principal point ({centre}, {centre})")
    print("per-mark MAD (px):")
    for lab, m in zip(labels, mad):
        note = "  <-- large: revisit detection" if m > 3 else ""
        print(f"  {lab:16s} {m:7.3f}{note}")
    print("wrote", canon_path)


if __name__ == "__main__":
    main()
