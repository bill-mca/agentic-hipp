#!/usr/bin/env python
"""Restitute frames onto the canonical fiducial frame (restitution Stage B).

Per frame (docs/image-restitution-spec.md): fit one affine (or similarity)
mapping the detected mark coordinates to the canonical output coordinates,
warp the frame directly onto the out_dim^2 canvas with cv2.warpAffine at
native dtype, reduce to uint8 grayscale (16-bit via percentile linear
stretch computed on the source frame; RGB via the channel reduction recorded
in the cohort's detection config), optional CLAHE, and write the result.
Every output is identical in dtype, size and principal-point position.

QC is computed in the same pass: restitution_qc.csv with before/after RMSE,
per-mark fit residuals and a transform decomposition; mark-stack grids (the
visual invariant — after restitution every fiducial must sit at the same
pixel), per-mark residual scatter, an RMSE bar chart and a frame montage;
and sfm_manifest.json listing exactly which images downstream SfM consumes.
Exit code 0 = all PASS, 1 = any FLAG, 2 = any FAIL.

Usage: hap-restitute <restitution.json> [--strict]
"""
import argparse
import datetime
import json
import os
import sys

import cv2
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import tifffile

from hap.canonical import fit_similarity, present_labels

DEFAULT_GATES = {
    "rmse_after_px": (1.5, 4.0),
    "worst_resid_px": (3.0, 8.0),
    "shear_deg": (0.05, 0.2),
}
STATUS = ["PASS", "FLAG", "FAIL"]
STATUS_COLOR = {"PASS": "tab:green", "FLAG": "orange", "FAIL": "tab:red"}


def fit_transform(src, dst, kind):
    """Fit src -> dst ((N,2) y,x arrays). Returns a 2x3 matrix A with
    dst ~ A @ [y, x, 1]."""
    if kind == "similarity":
        s, R, t = fit_similarity(src, dst)
        return np.hstack([s * R, t[:, None]])
    if kind == "affine":
        X = np.hstack([src, np.ones((len(src), 1))])
        A, *_ = np.linalg.lstsq(X, dst, rcond=None)
        return A.T
    raise ValueError(f"unknown transform {kind!r}")


def apply_affine(A, pts):
    return pts @ A[:, :2].T + A[:, 2]


def decompose(A):
    """Scale / rotation / shear diagnostics of the 2x2 part. Shear is the
    departure from orthogonality of the transformed axes (degrees); a clean
    similarity has shear 0."""
    M = A[:, :2]
    u, v = M[:, 0], M[:, 1]
    nu, nv = np.linalg.norm(u), np.linalg.norm(v)
    scale = float(np.sqrt(abs(np.linalg.det(M))))
    rotation = float(np.degrees(np.arctan2(u[1], u[0])))
    shear = float(90.0 - np.degrees(np.arccos(np.clip(u @ v / (nu * nv), -1, 1))))
    return scale, rotation, shear


def to_cv_matrix(A):
    """Convert our (y,x) 2x3 affine to cv2.warpAffine's (x,y) convention."""
    return np.array([[A[1, 1], A[1, 0], A[1, 2]],
                     [A[0, 1], A[0, 0], A[0, 2]]], dtype=np.float64)


def load_native(path, channel):
    """Load a frame at native dtype, RGB-reduced to one channel if needed."""
    a = tifffile.imread(path)
    if a.ndim == 3:
        cmap = {None: 0, "red": 0, "green": 1, "blue": 2}
        if channel == "lum":
            a = (0.299 * a[..., 0] + 0.587 * a[..., 1]
                 + 0.114 * a[..., 2]).astype(a.dtype)
        else:
            a = a[..., channel if isinstance(channel, int) else cmap[channel]]
    return np.ascontiguousarray(a)


def gate_level(value, thresholds):
    lo, hi = thresholds
    return 0 if value <= lo else (1 if value <= hi else 2)


def main():
    ap = argparse.ArgumentParser(
        description="Restitute frames to canonical geometry (Stage B)")
    ap.add_argument("config", help="restitution.json for the cohort")
    ap.add_argument("--strict", action="store_true",
                    help="manifest includes PASS frames only (default PASS+FLAG)")
    args = ap.parse_args()
    cfg = json.load(open(args.config))
    canon = json.load(open(cfg["canonical"]))
    det_cfg = json.load(open(cfg["detection_config"]))
    df = pd.read_csv(cfg["detections_csv"])
    labels = [l for l in present_labels(df) if l in canon["marks"]]
    canon_pts = np.array([canon["marks"][l] for l in labels])
    out_dim = canon["out_dim"]
    centre = np.array(canon["principal_point"])
    film = canon["film"]

    outdir = cfg["outdir"]
    qcdir = os.path.join(outdir, "qc")
    os.makedirs(qcdir, exist_ok=True)
    frame_paths = {os.path.basename(p): p for p in det_cfg["frames"]}
    channel = det_cfg.get("channel")
    transform_kind = cfg.get("transform", "affine")
    min_marks = cfg.get("min_marks", 4)
    gates = {**DEFAULT_GATES, **{k: tuple(v) for k, v in cfg.get("gates", {}).items()}}
    n_pass = cfg.get("gates", {}).get("n_marks_pass",
                                      6 if len(labels) >= 8 else len(labels))
    clahe_cfg = cfg.get("clahe", {"enabled": True, "clip_limit": 2.5})
    exclude_marks = cfg.get("exclude_marks", {})
    excluded = {fn: "config exclude_frames" for fn in cfg.get("exclude_frames", [])
                if fn in set(df.fileName)}

    stack_r = 80          # half-size of the mark-stack QC crops
    stacks = {l: [] for l in labels}   # (frame, crop) per mark
    montage = []
    rows = []
    for _, row in df.iterrows():
        fn = row.fileName
        if fn in excluded:
            continue
        det = np.array([[row[f"{l}_y"], row[f"{l}_x"]] for l in labels])
        valid = ~np.isnan(det[:, 0])
        used = valid & np.array([l not in exclude_marks.get(fn, []) for l in labels])
        rec = {"fileName": fn, "n_marks_used": int(used.sum())}
        # baseline: what a pure PP-centred crop (no rotation/scale fit) leaves
        before = det - np.array([row.pp_y, row.pp_x]) + centre - canon_pts
        rec["rmse_before_px"] = float(np.sqrt(np.nanmean(
            (before[valid] ** 2).sum(axis=1))))

        if used.sum() < min_marks:
            rec.update(status="FAIL", rmse_after_px=np.nan, worst_mark="",
                       worst_resid_px=np.nan, scale=np.nan, rotation_deg=np.nan,
                       shear_deg=np.nan,
                       fail_reason=f"only {used.sum()} usable marks < min_marks={min_marks}")
            rows.append(rec)
            excluded[fn] = rec["fail_reason"]
            print(f"{fn}: FAIL ({rec['fail_reason']}) — no output written")
            continue

        A = fit_transform(det[used], canon_pts[used], transform_kind)
        resid = np.full(len(labels), np.nan)
        resid[valid] = np.linalg.norm(
            apply_affine(A, det[valid]) - canon_pts[valid], axis=1)
        for l, r in zip(labels, resid):
            rec[f"resid_{l}_px"] = float(r) if np.isfinite(r) else np.nan
        rec["rmse_after_px"] = float(np.sqrt(np.mean(resid[used] ** 2)))
        wi = int(np.nanargmax(np.where(used, resid, -np.inf)))
        rec["worst_mark"], rec["worst_resid_px"] = labels[wi], float(resid[wi])
        rec["scale"], rec["rotation_deg"], rec["shear_deg"] = decompose(A)

        level = max(gate_level(rec["rmse_after_px"], gates["rmse_after_px"]),
                    gate_level(rec["worst_resid_px"], gates["worst_resid_px"]),
                    gate_level(abs(rec["shear_deg"]), gates["shear_deg"]),
                    0 if used.sum() >= n_pass else 1)
        rec["status"] = STATUS[level]
        rows.append(rec)
        if rec["status"] == "FAIL":
            excluded[fn] = (f"gate FAIL: rmse_after {rec['rmse_after_px']:.2f}px, "
                            f"worst {rec['worst_mark']} {rec['worst_resid_px']:.2f}px, "
                            f"shear {rec['shear_deg']:.3f}deg")

        # warp at native dtype, tone to uint8, optional CLAHE, write
        img = load_native(frame_paths[fn], channel)
        if img.dtype == np.uint16:
            p_min, p_max = np.percentile(img, (0.1, 99.9))
        warped = cv2.warpAffine(img, to_cv_matrix(A), (out_dim, out_dim),
                                flags=cv2.INTER_CUBIC)
        del img
        if warped.dtype == np.uint16:
            warped = (np.clip((warped.astype(np.float32) - p_min)
                              / max(p_max - p_min, 1e-6), 0, 1) * 255).astype(np.uint8)
        if clahe_cfg.get("enabled", True):
            warped = cv2.createCLAHE(
                clipLimit=clahe_cfg.get("clip_limit", 2.5),
                tileGridSize=(8, 8)).apply(warped)
        tifffile.imwrite(os.path.join(outdir, fn), warped, compression="zlib")

        for l, (cy, cx) in zip(labels, canon_pts):
            y, x = int(round(cy)), int(round(cx))
            stacks[l].append((fn, warped[max(0, y - stack_r):y + stack_r,
                                         max(0, x - stack_r):x + stack_r].copy()))
        montage.append((fn, rec["status"], cv2.resize(
            warped, (out_dim // 32, out_dim // 32), interpolation=cv2.INTER_AREA)))
        del warped
        print(f"{fn}: {rec['status']}  rmse {rec['rmse_before_px']:.1f} -> "
              f"{rec['rmse_after_px']:.2f} px, worst {rec['worst_mark']} "
              f"{rec['worst_resid_px']:.2f} px, shear {rec['shear_deg']:.4f} deg")

    qc = pd.DataFrame(rows)
    qc.to_csv(os.path.join(outdir, "restitution_qc.csv"), index=False)

    # --- QC plots -----------------------------------------------------------
    frac = canon_pts[:, 0] % 1, canon_pts[:, 1] % 1  # subpixel canonical pos
    os.makedirs(os.path.join(qcdir, "mark_stacks"), exist_ok=True)
    for j, l in enumerate(labels):
        crops = stacks[l]
        if not crops:
            continue
        ncol = 5
        nrow = int(np.ceil(len(crops) / ncol))
        fig, axs = plt.subplots(nrow, ncol, figsize=(2.4 * ncol, 2.6 * nrow))
        for ax in np.atleast_1d(axs).ravel():
            ax.axis("off")
        for ax, (fn, crop) in zip(np.atleast_1d(axs).ravel(), crops):
            ax.imshow(crop, cmap="gray")
            ax.plot(stack_r + frac[1][j] - 1, stack_r + frac[0][j] - 1,
                    "r+", ms=16, mew=1.2)
            ax.set_title(fn.replace(f"{film}_frame", "").replace(".tif", ""),
                         fontsize=8)
        fig.suptitle(f"{film} {l} — post-warp crops at the canonical position\n"
                     "(every mark must sit under the red cross)")
        fig.tight_layout()
        fig.savefig(os.path.join(qcdir, "mark_stacks", f"{l}.png"), dpi=100)
        plt.close(fig)

    ok = qc[qc.rmse_after_px.notna()]
    fig, axs = plt.subplots(2, 4, figsize=(16, 8))
    for ax, l in zip(axs.ravel(), labels):
        col = f"resid_{l}_px"
        if col in ok:
            ax.hist(ok[col].dropna(), bins=15, color="tab:blue", alpha=0.8)
        ax.set_title(f"{l} residual (px)")
        ax.grid(True, alpha=0.3)
    fig.suptitle(f"{film} — per-mark fit residuals across frames")
    fig.tight_layout()
    fig.savefig(os.path.join(qcdir, "residuals_per_mark.png"), dpi=110)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(max(8, 0.6 * len(qc)), 5))
    x = np.arange(len(qc))
    ax.bar(x - 0.2, qc.rmse_before_px, 0.4, color="lightgray", label="before")
    ax.bar(x + 0.2, qc.rmse_after_px, 0.4,
           color=[STATUS_COLOR[s] for s in qc.status], label="after (fit)")
    for lo_hi, ls in zip(gates["rmse_after_px"], ("--", ":")):
        ax.axhline(lo_hi, ls=ls, color="k", alpha=0.5)
    ax.set_xticks(x)
    ax.set_xticklabels([f.replace(f"{film}_frame", "").replace(".tif", "")
                        for f in qc.fileName], rotation=90)
    ax.set_ylabel("mark RMSE vs canonical (px)")
    ax.set_yscale("log")
    ax.set_title(f"{film} — restitution RMSE per frame (bar colour = status)")
    ax.legend()
    ax.grid(True, alpha=0.3)
    fig.tight_layout()
    fig.savefig(os.path.join(qcdir, "rmse_frames.png"), dpi=110)
    plt.close(fig)

    if montage:
        ncol = 5
        nrow = int(np.ceil(len(montage) / ncol))
        fig, axs = plt.subplots(nrow, ncol, figsize=(3.2 * ncol, 3.4 * nrow))
        for ax in np.atleast_1d(axs).ravel():
            ax.axis("off")
        for ax, (fn, status, thumb) in zip(np.atleast_1d(axs).ravel(), montage):
            ax.imshow(thumb, cmap="gray")
            ax.set_title(fn.replace(f"{film}_frame", "").replace(".tif", ""),
                         fontsize=9, color=STATUS_COLOR[status])
        fig.suptitle(f"{film} — restituted frames (downsampled x32)")
        fig.tight_layout()
        fig.savefig(os.path.join(qcdir, "montage.png"), dpi=100)
        plt.close(fig)

    # --- SfM manifest + exit code --------------------------------------------
    include_status = ("PASS",) if args.strict else ("PASS", "FLAG")
    included = [r["fileName"] for r in rows if r["status"] in include_status]
    manifest = {
        "film": film,
        "out_dim": out_dim,
        "principal_point": canon["principal_point"],
        "marks": canon["marks"],
        "strict": args.strict,
        "frame_status": {r["fileName"]: r["status"] for r in rows},
        "included": included,
        "excluded": excluded | {r["fileName"]: "status FLAG (--strict)"
                                for r in rows
                                if args.strict and r["status"] == "FLAG"},
        "derived": {"date": datetime.date.today().isoformat(),
                    "config": args.config,
                    "canonical": cfg["canonical"]},
    }
    with open(os.path.join(outdir, "sfm_manifest.json"), "w") as f:
        json.dump(manifest, f, indent=2)

    counts = qc.status.value_counts().to_dict() if len(qc) else {}
    print(f"\n{film}: {counts.get('PASS', 0)} PASS / {counts.get('FLAG', 0)} FLAG "
          f"/ {counts.get('FAIL', 0)} FAIL; manifest includes "
          f"{len(included)}/{len(df)} frames -> {outdir}/sfm_manifest.json")
    sys.exit(0 if not counts.get("FLAG", 0) and not counts.get("FAIL", 0)
             else (2 if counts.get("FAIL", 0) else 1))


if __name__ == "__main__":
    main()
