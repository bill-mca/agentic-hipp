# Why affine-only restitution is enough — goals and geometric scope

*Written 2026-07-09. Companion to `image-restitution-spec.md`, which defines
the tools; this explains what the restitution stage can and cannot correct,
and why the "cannot" is acceptable for the SfM pipeline this feeds.*

## The goal

Turn a solved cohort (detection recipe + per-frame fiducial coordinates)
into an image set that downstream SfM can treat as **one physical camera**:
identical dimensions, principal point at the same centre pixel, fiducial
marks at pixel-identical positions on every frame. That single-camera
property — not any absolute geometric truth — is the product.

## What we can correct: the per-frame linear (affine) component

Each scan differs from its neighbours by how the film happened to sit on
the scanner: translation, rotation, scale (scanner resolution drift —
CAC80 has two distinct scale regimes within one film), and small shear
from the scanner transport. All of these are affine, and all are fully
observable from our own detected fiducial coordinates plus the
self-derived canonical geometry. Restitution removes them exactly.

This is strictly more than "consistent cropping": after restitution the
per-frame linear component of scan distortion is *gone*, not merely framed
consistently.

## What we cannot correct: the nonlinear component

Two distortion sources are beyond an affine fit:

1. **Lens distortion** — radial (barrel/pincushion) and tangential
   distortion of the camera's objective. Removing it up front requires the
   camera's calibration certificate: distortion coefficients measured on a
   goniometer when the camera was in service. GA HAP films have no
   surviving certificates, no published scanning resolution, and no true
   fiducial positions in mm. None of this is recoverable from the scans.
2. **Non-affine film deformation** — film not lying perfectly flat on the
   scanner bed, differential shrinkage across a frame. Per-frame and
   non-repeatable, so no shared model could remove it even in principle.

Worth stating plainly: **upstream HIPP cannot de-warp either.** Its
`image_restitution` is also affine-only. A calibration report, where one
exists (e.g. NAGAP), buys upstream users three things we lack — absolute
scale (mm → pixel pitch), the calibrated focal length, and the true
principal point of autocollimation rather than the fiducial-intersection
point — but not nonlinear de-warping, which nobody does at this stage.

## Why that's fine: modern SfM self-calibrates

Modern SfM (COLMAP, Metashape) floats the interior orientation during
bundle adjustment: focal length, principal point offset, and radial
distortion (Brown-model k1/k2/…). The lens distortion we can't remove is
*estimated* instead of corrected up front. This is precisely the published
HSfM approach (Knuth et al. 2023, the lineage of this toolchain): affine
restitution only, then let SfM self-calibrate.

The subtlety is that restitution is what makes self-calibration *work
well*, not just possible:

- Self-calibration is robust only when many images constrain **one shared
  camera model**. Raw scans cannot share a model — each frame has its own
  scanner-induced rotation, scale, and PP offset baked in — so each image
  would need its own camera, and per-image self-calibration is weak and
  unstable.
- Restituted frames genuinely are one camera in pixel space. A single
  shared model is then constrained by tie points from the entire film at
  once, and the distortion estimate comes out well-determined.

So the division of labour is:

| Distortion | Handled by | How |
|---|---|---|
| Scanner translation / rotation / scale / shear | **us** (`hap-restitute`) | exact affine removal per frame |
| Lens radial + tangential distortion | SfM bundle adjustment | Brown-model self-calibration on one shared camera |
| Focal length, true PP offset | SfM bundle adjustment | floated; our fiducial-intersection PP is the initial centre |
| Per-frame film unflatness | nobody | non-repeatable; becomes small residual noise in the bundle |

## Honest caveats

1. **Weak-geometry focal drift.** Self-calibrated focal length is poorly
   constrained when network geometry is weak — near-nadir imagery over
   flat terrain is the classic case, and aerial survey photography is
   exactly that. Scale/focal can drift until pinned by ground control or
   co-registration to a reference DEM (HSfM co-registers to a DEM for this
   reason). That is downstream of this repo, but it is the reason the SfM
   stage cannot be *purely* self-calibrating end to end.
2. **Our principal point is the fiducial-intersection point**, which on a
   calibrated camera can sit a few tens of microns from the principal
   point of autocollimation. Harmless here: SfM estimates (cx, cy) anyway;
   our PP only needs to be a consistent initial centre, which it is.
3. **Data-strip metadata is an untapped seed.** Many frames carry the
   nominal focal length (e.g. 152.4 mm) on the margin instrumentation.
   Without pixel pitch we can't convert it to pixels exactly, but combined
   with the fiducial-frame extent it gives a sane initial focal guess for
   bundle adjustment rather than a blind default.

## Success criterion

The restitution stage succeeds if an SfM run configured with **one camera
model shared across all frames of a cohort** converges with tie-point
reprojection residuals showing no per-frame systematic pattern — i.e. the
only interior-orientation signal left in the data is the lens itself,
which is exactly the part SfM is equipped to estimate.

## Empirical results: the two-arm experiments (2026-07-09)

Both pilot cohorts were run through the identical sparse-only COLMAP
pipeline (RADIAL, `single_camera 1`, PP fixed at centre) in two arms:
**(A)** restituted frames and **(B)** a naive centre-crop control — same
out_dim, tone and CLAHE, no geometric correction. Residuals gate arm A;
the cross-arm comparison measures restitution's marginal value.

| | CAC88 (14 fr, single scan regime) | CAC80 (63 fr, two scale regimes) |
|---|---|---|
| registered (A / B) | 14/14 / 14/14 | 63/63 / 63/63 |
| mean reproj err (A / B) | 1.285 / 1.280 px | 1.301 / 1.292 px |
| per-frame RMS, cohort σ (A / B) | 0.054 / 0.056 px | 0.072 / 0.080 px |
| self-cal f (A / B) | 17 656 / 17 862 px (**+1.2 %**) | 16 681 / 16 759 px (**+0.47 %**) |
| k1 (A / B) | −0.0115 / −0.0129 (**+12 %**) | −0.0102 / −0.0104 (+1.7 %) |

**Arm A passes the success criterion on both cohorts** — full
registration, single model, no per-frame systematic residual pattern
(all bias/rms < 0.04, no frame beyond +3σ).

**The arms are residual-indistinguishable on both cohorts** — including
CAC80, which was expected to be the discriminating case. CAC80's two
scan-scale regimes (~0.09 % in every mark distance, frames ≤5022 vs
≥5025) produced **no bimodal per-frame pattern in the naive arm**
(regime means 1.554 vs 1.581 px, paired per-frame RMS diff
−0.013 ± 0.042 px). In hindsight the mechanism is clear: over
near-nadir imagery a per-frame image scale is absorbed almost exactly
by that frame's estimated flying height (the same f ↔ H correlation as
caveat 1), just as per-frame rotation is absorbed by camera roll and
translation by pitch/yaw. **Bundle adjustment with per-frame exterior
orientation can absorb the entire per-frame affine component**; scan
affines are invisible to reprojection residuals on any cohort, clean
or not.

What does *not* wash out is the shared interior orientation: the naive
arm's self-calibrated intrinsics shifted on both cohorts (f +1.2 % /
+0.47 %, k1 +12 % / +1.7 %) — per-frame inconsistency traded into the
one estimate downstream products actually depend on, in a parameter
that is weakly observable (caveat 1) and so cannot be trusted to
re-absorb it. The revised claim for restitution's SfM value is
therefore: **not lower residuals, but an uncontaminated shared camera
model** — plus the by-construction guarantees that don't depend on BA
at all (single-camera property across heterogeneous cohorts where
naive cropping isn't even well-defined, and pinned PP/fiducial
geometry for downstream absolute orientation). Reprojection-residual
parity between the arms is the expected outcome, not a failure.
Harnesses: `workspace/{CAC88,CAC80}/sfm_qa{,_naive}/`.
