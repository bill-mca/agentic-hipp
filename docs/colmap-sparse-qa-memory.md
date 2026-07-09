# COLMAP sparse QA — memory footprint and `max_image_size` mechanics

*Written 2026-07-09. Companion to `restitution-rationale.md` (which defines
the sparse-BA success criterion) and to the "SfM validation of restituted
CAC88" task in `ops/backlog.md`. This documents why a sparse-only COLMAP
run on restituted frames fits comfortably in RAM, which knobs bound the
peak, and — verified against COLMAP source — what
`SiftExtraction.max_image_size` actually does to the geometry we will be
reading residuals from.*

## The concern, and the short answer

Restituted frames are large (CAC88: 14 frames, 15216×15216 8-bit
grayscale, ~231 Mpx / ~215 MB each; 3.0 GB total), and the validation
host has 62 GiB RAM. The worry was that a COLMAP run could exhaust it.

It won't, for the run we actually need: COLMAP never holds the dataset in
memory. Feature extraction streams one image per worker thread into an
on-disk SQLite database; matching loads feature descriptors (not pixels)
pairwise; the sparse mapper holds keypoints and 3D points only. Peak RAM
is **images-in-flight × per-image working set**, not dataset size. With
default settings the sparse pipeline on CAC88 should peak in the low
single-digit GB. The genuine RAM monsters — dense stereo and full-res
SIFT — are both out of scope for this QA (see backlog: dense
reconstruction is explicitly NOT needed; sparse BA is where the camera
model and residuals live).

## How `max_image_size` is implemented

Verified against COLMAP `main` (2026-07):
`src/colmap/controllers/feature_extraction.cc` and
`src/colmap/sensor/bitmap.cc`. `SiftExtraction.max_image_size` (default
**3200**) is a per-image resize step inside the extraction pipeline,
between decode and SIFT:

1. **Full-res decode happens first.** The reader thread loads the
   complete image into a bitmap and records the *original* dimensions as
   the camera's width/height. The ~232 MB decode of each 15216² frame is
   unavoidable; `max_image_size` does not reduce this transient.
2. **A dedicated `ImageResizerThread` downsamples.** If the longest side
   exceeds `max_image_size`, it computes
   `scale = max_image_size / max(width, height)` and resizes both
   dimensions by that one factor — aspect preserved, longest side lands
   exactly on the cap. Current COLMAP resizes via OpenImageIO's
   `ImageBufAlgo::resize` with the library default filter (windowed-sinc,
   properly anti-aliased). Older builds used FreeImage with a bilinear
   filter; depending on the vintage of the container's COLMAP it could be
   either, but the geometry handling below is the same.
3. **SIFT runs on the small bitmap.** This is where the memory and CPU
   saving lives: float pyramids are built at 3200 px, not 15216 px
   (~40 MB vs ~1–2 GB per image per thread).
4. **Keypoints are scaled back before storage.** `ScaleKeypoints(...)`
   multiplies each keypoint's position (and scale) by
   `original_dim / resized_dim`. The database stores keypoints in
   **full-resolution pixel units**, against a camera whose recorded
   width/height are the original 15216².

### Consequences for reading the QA results

- **All downstream geometry is in full-res pixel units.** Matching,
  mapping, bundle adjustment, and the reprojection residuals we inspect
  are expressed against the original 15216 px frame. Residual numbers are
  directly comparable across reruns at different `max_image_size`.
- **The precision limit is the scale factor.** At the 3200 default,
  features are localized on a grid 15216/3200 ≈ **4.76×** coarser than
  native. Expect reprojection RMS of a few full-res pixels, not the
  sub-pixel figures the restitution QC reports (rmse_after 0.14–0.41 px
  is a fiducial-fit number; the two are not comparable). The pass/fail
  criterion — *no per-frame systematic pattern in residuals* — is
  unaffected: downsampling raises the noise floor uniformly, it does not
  introduce per-frame structure.
- **It governs extraction only.** Matching and sparse mapping never touch
  pixels again, so `max_image_size` fully determines pixel-related memory
  for the sparse pipeline. (Same-named options exist under dense stereo
  and undistortion; different stages, out of scope here.)

### Option names in COLMAP 4.x

The container (`colmap-cpu:4.1.0`) rejects the historical option names
used above. In 4.x the extractor-agnostic options moved namespaces:
`--SiftExtraction.{use_gpu,num_threads,max_image_size}` are now
`--FeatureExtraction.*`, and `--SiftMatching.use_gpu` is
`--FeatureMatching.use_gpu`. `FeatureExtraction.max_image_size` defaults
to **-1**, which resolves per extractor type at runtime
(`EffMaxImageSize()` in `src/colmap/feature/extractor.cc`): **3200 for
SIFT**, 1600 for ALIKED — so the effective default is unchanged.
`ExhaustiveMatching.block_size` kept its name.

## The memory knobs, biggest first

1. **`--SiftExtraction.max_image_size`** — leave at the 3200 default (or
   lower). The only way extraction gets dangerous is raising it toward
   full resolution.
2. **`--SiftExtraction.num_threads`** — each extraction thread decodes
   one full frame (~232 MB) before the resize, so peak decode RAM ≈
   threads × ~0.5 GB. Set 2–4 for a hard bound; 12 threads is still only
   a few GB transient.
3. **`--ImageReader.image_list_path`** — the literal "small batches"
   lever, kept in the back pocket for bigger cohorts or multi-cohort
   runs. Extraction and matching accept an image list and accumulate into
   the same `database.db`, so features can be extracted N frames at a
   time across separate invocations with an identical end result — the
   database is the state, not memory. Also buys resumability.
4. **`--ExhaustiveMatching.block_size`** (default 50) — bounds how many
   images' descriptors are in RAM during matching (~1 MB per image at
   8k features). Irrelevant at 14 images; matters at hundreds.
5. **Downscaled source copies** (`gdal_translate -outsize 25% 25%`) — an
   alternative that bounds every stage at the source. Valid for the
   convergence/pattern criterion, but residuals then come out in
   downscaled pixel units, losing comparability. Prefer the
   `max_image_size` route, which gives the same compute saving without
   changing the reporting units.
6. **Safety net** — run the container with `--memory=48g
   --memory-swap=48g` so a runaway is OOM-killed inside the container
   instead of grinding the host into swap (the host has only 2 GiB swap,
   typically near-full — worth clearing before a long run).

## Recommended shape of the CAC88 run

One pass, no batching needed: defaults plus
`--SiftExtraction.num_threads 4`, `--ImageReader.single_camera 1`
(per the backlog task), container memory cap as insurance. Expected peak
low single-digit GB against 62 GiB. Revisit knob 3 when a cohort no
longer fits this profile.
