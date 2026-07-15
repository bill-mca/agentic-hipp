# Image Restitution — Specification

*Drafted 2026-07-09. Status: spec, not yet implemented.
See `restitution-rationale.md` for why affine-only restitution is the right
scope and how it hands off to SfM self-calibration.*

## Purpose

Close the gap between fiducial detection and Structure-from-Motion. Today the
pipeline ends at per-frame fiducial coordinates plus QC evidence
(`hap-fiducials` → `hap-qc` → `hap-qc-visual`). This spec adds the final
stage: transform every frame so its fiducial marks land at identical pixel
positions, crop to a uniform size centred on the principal point, and emit a
set of images ready for SfM — with QC that gives an agent numeric
backpressure until the set converges.

The design borrows the shape of upstream HIPP's
`hipp.batch.image_restitution` (affine to true coordinates → warp → crop
about PP → CLAHE) but cannot wrap it directly:

1. **No external calibration exists.** HIPP expects
   `fiducial_coordinates_true_mm` from a camera calibration report. GA HAP
   films have none, and scanning resolution (mm/px) is unpublished and varies
   (CAC80 has two scan-scale regimes within one film). The "true" geometry
   must be *derived from our own detections* — self-calibration.
2. **Interface mismatch.** HIPP's function assumes its own CSV column layout,
   mm units, and float64 whole-frame warps (prohibitive on ~2 GB SOC694
   frames). We keep our column schema, work in pixels, and warp with
   `cv2.warpAffine` at native dtype.

Two new config-driven CLIs, matching the existing pattern:

| CLI | Input | Output |
|---|---|---|
| `hap-canonical <config.json>` | detections CSV + detection QC flags | `cohorts/<FILM>/canonical_coordinates.json` |
| `hap-restitute <config.json>` | frames + detections + canonical coords | restituted images + `restitution_qc.csv` + QC plots + SfM manifest |

## Stage A — `hap-canonical`: derive the camera's canonical geometry

The camera's fiducial layout is physically fixed; every good detection is a
noisy, translated, rotated, scaled observation of it. Recover it:

1. **Select frames**: start from all frames in the detections CSV, drop
   frames listed in the detection-stage flag file (`qc/FLAGGED_FRAMES.txt`)
   and any in the config's `exclude_frames`.
2. **Align**: per frame, take detected mark coordinates relative to the
   frame's principal point; similarity-align each frame's mark set to a
   common reference (generalized Procrustes — translation, rotation, scale).
   Scale normalization is what makes CAC80's two scan regimes coexist.
3. **Aggregate**: per-mark coordinate = component-wise **median** across
   aligned frames. Report per-mark MAD as a spread diagnostic.
4. **Fix the output frame**: express canonical coordinates in **pixels of
   the output image**: an `out_dim × out_dim` canvas with the principal
   point at the exact centre `((out_dim-1)/2, (out_dim-1)/2)`. The reference
   scale is the cohort median frame scale (so warps are near scale-1);
   `out_dim` defaults to the size that contains all marks plus a configurable
   margin, rounded to a multiple of 16.

Output `canonical_coordinates.json` (a cohort deliverable, committed):

```json
{
  "film": "CAC80",
  "out_dim": 16000,
  "principal_point": [7999.5, 7999.5],
  "marks": {"corner_tl": [y, x], "...": "..."},
  "mark_mad_px": {"corner_tl": 0.4, "...": "..."},
  "n_frames_used": 61,
  "excluded_frames": ["CAC80_frame5044.tif"],
  "derived": {"date": "...", "detections_csv": "...", "git": "..."}
}
```

Deterministic given the same inputs; re-running after detection improvements
is expected and cheap.

## Stage B — `hap-restitute`: rectify, crop, enhance

Per frame, in one pass (no intermediate full-frame files):

1. **Fit transform**: estimate a single affine (default; `"similarity"`
   selectable for diagnosis) mapping *detected* mark coordinates →
   *canonical* output coordinates. NaN marks and marks listed in the
   config's per-frame `exclude_marks` are dropped from the fit. Require
   `min_marks` (default 4) survivors; fewer → frame FAILs, no output image.
2. **Warp**: `cv2.warpAffine` the frame directly onto the `out_dim²` canvas
   (fit + warp in one transform — HIPP's separate transform-then-crop steps
   collapse into this). Interpolation: bicubic default.
3. **Tone**: reduce to 8-bit grayscale — 16-bit via percentile linear
   stretch (`hipp.image.img_linear_stretch` semantics), RGB via the
   channel reduction recorded in the cohort's detection config. Then
   optional CLAHE (`clahe": {"enabled": true, "clip_limit": 2.5}`), default
   **on** (it measurably helps SfM keypoint matching; disable for archival
   renders).
4. **Write**: `workspace/<FILM>/restituted/<frame>.tif` — every output
   identical in dtype (uint8), size (`out_dim²`), and PP position.

### Restitution QC (computed in the same run)

Per frame, written to `workspace/<FILM>/restituted/restitution_qc.csv`:

- `rmse_before_px`, `rmse_after_px` — mark-position RMSE vs canonical,
  before/after the fitted transform (after = fit residual).
- Per-mark residuals `resid_<mark>_px` — a single bad detection shows up
  here as one outlier; this is the agent's pointer to *which* mark to fix.
- `worst_mark`, `worst_resid_px`, `n_marks_used`, transform scale/rotation/
  shear decomposition (shear ≈ 0 expected; large shear = suspect fit).
- `status`: **PASS / FLAG / FAIL** (gates below).

QC plots to `workspace/<FILM>/restituted/qc/`:

- **Mark-stack grids** — for each mark, a grid of small post-warp crops at
  the canonical location across all frames. This is the visual invariant:
  after restitution every fiducial must sit at the same pixel. Misalignment
  is visible at a glance.
- Residual scatter per mark (all frames overplotted) — reveals systematic
  patterns (e.g. film deformation) vs random noise.
- RMSE-before/after bar chart per frame, coloured by status.
- Downsampled montage of restituted frames for gross sanity (orientation,
  crop coverage, tone).

### Gates (the backpressure)

Defaults, overridable per cohort in config:

| Gate | PASS | FLAG | FAIL |
|---|---|---|---|
| `rmse_after_px` | ≤ 1.5 | ≤ 4.0 | > 4.0 |
| `worst_resid_px` | ≤ 3.0 | ≤ 8.0 | > 8.0 |
| `n_marks_used` | ≥ 6 (8-mark) / 4 | ≥ min_marks | < min_marks |
| shear (deg) | ≤ 0.05 | ≤ 0.2 | > 0.2 |

Frame status = worst gate hit. Exit code: 0 all PASS, 1 any FLAG, 2 any FAIL
— so a driving agent (or ralph loop) gets convergence state without parsing.

### SfM manifest

`workspace/<FILM>/restituted/sfm_manifest.json`: the deliverable index —
`out_dim`, PP pixel, canonical mark coordinates, per-frame status, the list
of **included** images (PASS + FLAG by default; `--strict` for PASS only),
and excluded frames each with machine-readable reason. Downstream SfM
consumes exactly this list; "full set of images ready for SfM" means *this
manifest's included set*, with every exclusion accounted for.

## The agent loop (skill)

A companion process doc, `docs/image-restitution-guidelines.md`, will define
the skill the way `fiducial-detection-guidelines.md` defines detection. The
loop it encodes:

1. Run `hap-canonical`, inspect mark MADs (large MAD ⇒ detection-stage noise
   — go back to detection before proceeding).
2. Run `hap-restitute`. Read `restitution_qc.csv`.
3. For each FLAG/FAIL frame, diagnose from per-mark residuals:
   - one outlier mark → verify against the detection closeup; if the
     detection is wrong, fix detection (or add to `exclude_marks`) and
     re-run from the appropriate stage;
   - uniform high residuals → frame-level problem (wrong scan regime,
     damaged frame) → exclude frame with reason;
   - many frames flagged → the canonical geometry or detection recipe is
     wrong; return to Stage A or to detection iteration.
4. Repeat until exit code 0, or every non-PASS frame has a documented
   exclusion. Record the outcome in the cohort's `characterization.md`.

Convergence = the mark-stack grids show pixel-identical marks, gates pass,
and the manifest accounts for 100 % of the cohort's frames.

## Config

One `restitution.json` per cohort (committed beside `config.json`):

```json
{
  "detections_csv": "cohorts/CAC80/fiducial_coordinates.csv",
  "canonical": "cohorts/CAC80/canonical_coordinates.json",
  "outdir": "workspace/CAC80/restituted",
  "transform": "affine",
  "min_marks": 4,
  "clahe": {"enabled": true, "clip_limit": 2.5},
  "gates": {"rmse_after_px": [1.5, 4.0]},
  "exclude_frames": [],
  "exclude_marks": {"CAC80_frame5031.tif": ["corner_br"]}
}
```

`hap-canonical` reads the same file (it needs `detections_csv`,
`exclude_frames`, and optional `out_dim`/`margin` overrides).

## Implementation notes

- New module `src/hap/restitute.py` (+ `src/hap/canonical.py`), entry points
  `hap-restitute`, `hap-canonical` in `pyproject.toml`.
- Reuse `hipp.image` primitives where the dtype allows; the orchestration,
  Procrustes alignment, and QC are ours. `hipp.math` covers the small
  geometry helpers already used by `hap/fiducials.py`.
- Memory: process one frame at a time; never hold more than one full-res
  frame plus its warp target. `cv2.warpAffine` on uint8/uint16 keeps SOC694
  (~2.4 GB RGB16) feasible; reduce RGB→gray *before* warping.
- All raster outputs are regenerable from recipe + frames ⇒ live under
  `workspace/` (gitignored). Committed artifacts: `canonical_coordinates.json`,
  `restitution.json`, characterization updates.

## Out of scope

- True interior-orientation calibration in mm (no scanning resolution is
  known; SfM self-calibrates focal length, so pixel-frame restitution
  suffices).
- Fiducial-proxy detection for frames with cropped-out marks (upstream HIPP
  has it; no GA HAP cohort has needed it yet).
- Archive download, footprints, GeoTIFF optimization (upstream features out
  of scope for this toolkit).
