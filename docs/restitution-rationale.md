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
