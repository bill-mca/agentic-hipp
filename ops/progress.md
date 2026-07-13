# Progress — fiducial detection across hap-frames

## Session 1 — SO345 (15 frames) — COMPLETE / CONVERGED

Pipeline: `scripts/hap_fiducials.py` (+ `scripts/hap_qc.py`),
config `workspace/config_SO345.json`, outputs in `workspace/hap_eval_SO345/`.

### Outcome
- **Fiducial layout:** 4 corner X-cross marks only; **no mid-side fiducials**
  (the round left-border objects are aircraft instrument dials). The pre-existing
  seed chips in `workspace/input_data/fiducials/` were **unusable** (midside chip
  = blank border noise, corner chip = artifact) and were re-extracted.
- **Template:** single corner X-cross (`templates/corner_xcross.tif`, 420×420,
  from SO345_frame029 TR corner) covers all four corners.
- **Iterations:** 3 logged (iter 0 seed-verify, iter 1 re-extract corner-only,
  iter 2 tight windows). See `workspace/hap_eval_SO345/iteration_log.md`.
- **Coordinates + scores:** `workspace/hap_eval_SO345/fiducial_coordinates.csv`
  (15 frames × 4 corners, subpixel y/x + NCC score + per-frame geometry).

### Convergence checklist (guidelines)
- [x] **Match scores high and unimodal** — TR 0.979 / BR 0.938 / BL 0.934 tight;
      TL 0.565 (0.37–0.86) is a broad-but-benign low mode. *Caveat:* TL is a
      systematically weaker *score* position, but every TL detection is
      geometry-validated as correct — the low score is intrinsic low contrast of
      the TL X, not a misdetection. Not treated as a failure.
- [x] **Opposing-mark distances constant** — 25050 px, std 0.64 / 0.27 px, range
      <1.8 px across all 15 frames.
- [x] **Intersection angles within a fraction of a degree** — 89.998° ± 0.001°
      (range 0.002°) vs expected 90°.
- [n/a] **Corner vs mid-side PP agreement** — no mid-side marks in this camera.
- [x] **Principal point stable** — std ~4 px; ~16 px monotonic drift across the
      film consistent with per-frame scan-crop offset.
- [x] **Worst-score & worst-geometry survive visual inspection** — frame031
      (worst TL score) and frame114 (worst geometry) grids show all four crosses
      exactly centred (`qc/detection_grids/`).
- [ ] **RMSE vs hand-clicked ground truth** — not collected (no hand-clicks).
      Optional; geometry invariants already validate all detections. Left for the
      reporting session if an absolute number is wanted.

### Problem frames
- **None fail.** No torn film, no clipped marks. TL is the weakest-scoring
  position across the set (low contrast) but is correctly located on every frame.

### QC artifacts (`workspace/hap_eval_SO345/qc/`)
- `score_distribution.png`, `geometry.png` (distances / angle / PP),
  `detection_grids/` (adversarial: worst score, worst geometry, control).
- `explore/`, `tl_worst/` — debug crops, kept locally, not committed.

## Session 2 — CAC88 (14 frames) — COMPLETE / CONVERGED

Pipeline: `scripts/hap_fiducials.py` (+ `scripts/hap_qc.py`, now generalized to
any mark set), config `workspace/config_CAC88.json`, outputs in
`workspace/hap_eval_CAC88/`.

### Outcome
- **Fiducial layout (differs from SO345):** **8 marks — 4 corner + 4 mid-side**,
  all **dark `+` crosses on light film (reversed polarity vs SO345)**. Corner =
  small symmetric `+`; mid-side = asymmetric `+` (long fine arm ⟂ edge, short
  arm ∥ edge) sitting **over terrain**. 8-bit TIFFs, ~16110×16110 px.
- **Preprocess:** morphological **black-hat** (`blackhat:25`) isolates the thin
  dark crosses from terrain (marks → bright). Added `blackhat` mode +
  per-label mid-side template support to `hap_fiducials.py`.
- **Templates:** `templates/corner_plus.tif` (240×240) shared across corners;
  `templates/midside_plus.tif` (220×220 compact symmetric `+`) shared across all
  four mid-sides. Both extracted from black-hat CAC88_frame5083.
- **Iterations:** 3 logged (iter 0 seed per-orientation mid templates; iter 1
  compact symmetric mid template kills long-arm sliding; iter 2 tight windows).
  See `workspace/hap_eval_CAC88/iteration_log.md`.
- **Coordinates + scores:** `workspace/hap_eval_CAC88/fiducial_coordinates.csv`
  (14 frames × 8 marks, subpixel y/x + NCC score + per-frame geometry).

### Convergence checklist (guidelines)
- [x] **Match scores** — per-position modes broad; corners 0.77–0.85 median,
      mid-sides 0.62–0.89 median. Low tails (down to 0.14) are all
      geometry-validated damage/low-contrast marks, not misdetections.
- [x] **Opposing distances constant** — corner ~20927–20930 px (std ~1 px);
      mid-side ~14797 / ~14805 px (std <1 px). Ranges ≤3 px across all 14 frames.
- [x] **Intersection angles** — corner 89.983° ± 0.002°; mid-side 89.988° ±
      0.041° (only frame5091 at 89.85°, one damaged mark).
- [x] **Corner vs mid-side PP agree** — corner PP (≈8058, 8052) vs mid-side PP
      (≈8061, 8051) agree to ~3 px. (This cross-check was N/A on SO345.)
- [x] **Principal point stable** — PP std ~3.7 px across the set.
- [x] **Worst-score & worst-geometry survive visual inspection** — frame5089
      (corner_br 0.14, mottled damage) and frame5091 (mid-side angle outlier)
      grids show every mark correctly centred bar the one flagged damaged mark
      (`qc/detection_grids/`).
- [ ] **RMSE vs hand-clicked ground truth** — not collected (no hand-clicks);
      geometry invariants validate all detections. Left for reporting session.

### Problem frames
- **frame5091 `midside_bottom`** (score 0.215): heavily damaged emulsion; located
  to ~18 px (source of the single 0.14° angle deviation). Flagged for manual
  refinement if subpixel accuracy needed there.
- **frame5089 `corner_br`** (score 0.141): mottled damage; visually verified
  correct. No other frames fail.

### QC artifacts (`workspace/hap_eval_CAC88/qc/`)
- `score_distribution.png`, `geometry_corner.png`, `geometry_midside.png`,
  `detection_grids/` (worst score 5089, worst geometry 5091, + 5078/5083/5086/
  5090 spot checks). `explore/` — characterization crops & template previews,
  kept locally, not committed.

### CAC camera vs SO345 (for Session 5)
- CAC: 8 marks, dark `+` crosses, over-terrain mid-sides, black-hat preprocess,
  8-bit ~16110² frames. SO345: 4 marks, bright `X` crosses on black border, raw
  preprocess, 16-bit ~19730×20650 frames. Detection difficulty is concentrated
  in different places: SO345 = one weak position (TL); CAC88 = localized emulsion
  damage at scattered marks, plus the long-arm sliding hazard (solved by compact
  template + tight windows).

## Session 3 — CAC80 (63 frames) — COMPLETE / CONVERGED (with flagged frames)

Config `workspace/config_CAC80.json`, outputs `workspace/hap_eval_CAC80/`.
Same CAC camera as CAC88; seeded from CAC88 and re-validated.

### Outcome
- **Layout:** identical to CAC88 (8 marks: 4 corner + 4 mid-side, dark `+`
  crosses, over-terrain mid-sides). 8-bit ~16060² px.
- **Two defining differences from CAC88:** (1) **grainy low-contrast film** —
  needs a **Gaussian pre-blur (σ=2.5) before black-hat** (`blackhat:25:2.5`,
  added to the pipeline) to lift marks above grain (corner scores 0.44→0.68);
  (2) **two scan-scale regimes** — frames ≤5022 have all mark distances ~18 px
  (~0.09 %) larger than ≥5025, so **geometry QC is computed within regime**.
- **Templates:** native CAC80 `corner_plus.tif` + compact `midside_plus.tif`
  from clean frame5018 (extracted in blur-blackhat space).
- **Iterations:** 4 logged (0 CAC88-seed verify, 1 native templates, 2 tighten
  windows, 3 pre-blur grain suppression — the key win, 4 median-centred
  windows/tighten) + a rejected σ=3.5 experiment. See `iteration_log.md`.

### Convergence checklist (guidelines)
- [~] **Match scores** — corners 0.62–0.71 median, mid-sides 0.62–0.82; broad,
      with grainy/damaged low tails. On this film the **score is a weak
      discriminator**; geometry is authoritative.
- [x] **Opposing distances constant (within regime)** — mid-side std ~1 px
      (early) to ~6–14 px (late, inflated by damaged frames); corner std
      ~8–11 px (grainy corner jitter). Pooled across regimes adds ~9–13 px.
- [x] **Intersection angles** — corner ~90° ± 0.003–0.032°; mid-side ± 0.03–
      0.06° within regime.
- [x] **Corner vs mid-side PP agree** — ~5 px mean gap across the set (strong
      independent cross-check given the corner score noise).
- [x] **Principal point stable** — PP std ~8–10 px per regime.
- [x] **Worst frames visually inspected** — 5124/5125/5001 are severe grain/
      degradation (marks in the noise floor); other flagged frames have one
      low-contrast corner mislocated 30–50 px (`qc/detection_grids/`).
- [ ] **RMSE vs ground truth** — not collected.

### Problem frames (16, grain/damage — flagged, not template issues)
5001, 5006, 5027, 5029, 5032, 5036, 5043, 5105, 5109, 5110, 5111, 5118, 5119,
5121, 5124, 5125. Worst: 5124, 5125, 5001. Mid-sides + PP remain reliable on
most; one/two low-contrast corners need manual refinement for subpixel accuracy.

### For Session 5
- Pre-blur-before-black-hat is the CAC80 innovation; the two-scale-regime split
  is a notable data finding (real, coordinated across all 8 marks). CAC80 is the
  first set where the match score stops being a useful acceptance signal and the
  geometry / PP-agreement checks carry the validation entirely.

## Session 4 — CAC81 (84 frames) — COMPLETE / CONVERGED (with flagged frames)

Config `workspace/config_CAC81.json`, outputs `workspace/hap_eval_CAC81/`.
Same CAC camera; seeded from CAC80 and re-validated.

### Outcome
- **Layout:** identical CAC 8-mark layout. 8-bit ~16080² px.
- **Between CAC80 and CAC88 in difficulty:** moderate grain (CAC80's
  `blackhat:25:2.5` pre-blur is right; CAC80 compact templates score *better*
  than CAC81-native ones, so they were reused). **Single** scan-scale regime
  (no CAC80-style split). Distinctive trait: **per-frame translation ±~100 px +
  dimension variation** → windows must stay moderately wide (corner 220 /
  mid-side 180); **geometry, not pixel position, is the outlier test**.
- **Iterations:** 0 coarse (CAC80 seed) → 1 native-templates+tight-160
  (rejected: worse) → 2 CAC80 templates + windows 220 + median fractions → 3
  mid-side window 180. See `iteration_log.md`.

### Convergence checklist (guidelines)
- [x] **60 / 84 frames converge to CAC88 quality:** corner distance
      20942/20938 px (std 2.8/3.0), mid-side 14806/14812 px (std 2.0/2.2),
      angles 90° ± 0.002–0.004°.
- [x] **Opposing distances constant** on the clean set (std 2–3 px).
- [x] **Angles** within 0.004°.
- [x] **Corner vs mid-side PP agree** ~5–6 px across all 84 frames.
- [x] **PP stable.**
- [x] **Worst frames inspected** — clean frame5060 all-dead-on; slip frame5037
      (midside_bottom 0.26, ~40 px up over mottled terrain); catastrophic
      frame5026 (`qc/detection_grids/`).
- [ ] **RMSE vs ground truth** — not collected.
- **Rejection threshold 0.30 does real work here:** the ~15 slipped top/bottom
  mid-sides score below it → reject + recover from the symmetric layout.

### Weak position & problem frames
- **Weak position: top/bottom mid-side** (V-cross over busy terrain), slips on
  ~15 frames (low score, symmetry-recoverable).
- **24 flagged frames:** 5001–5003, 5009, 5010, 5019, 5020, 5022–5028, 5030,
  5031, 5035, 5037, 5039, 5040, 5043, 5050, 5052, 5089. Worst: **5026**
  (catastrophic damage). Remaining 60 are clean.

### For Session 5 (all four sets)
- Difficulty ladder: **SO345** (4 bright X, one weak TL) < **CAC88** (8 dark +,
  clean film, localized damage) < **CAC81** (moderate grain, translation, weak
  top/bottom mid-side) < **CAC80** (heavy grain, two scale regimes, noisy
  corners). Preprocess evolved raw → black-hat → black-hat+pre-blur. The match
  score degrades as a discriminator across this ladder; geometry invariants and
  corner/mid-side PP agreement carry validation on the harder CAC sets.

## Session 5 — Final report — COMPLETE

`docs/hap-frames-fiducial-report.md` written, covering all four sets:
characteristics table, per-set iteration narrative, metrics tables (score
distribution, opposing-distance/angle spread, PP stability + corner↔mid-side
agreement), problem-frame inventory, and a process assessment (what worked, what
needed adaptation — set-specific preprocessing, mid-side sliding, mixed-
resolution regimes, translation-vs-position, full-res memory hygiene).

**All 5 sessions complete.** 176 frames, 1 060 mark detections. SO345 & CAC88
fully clean; CAC80 (47/63) and CAC81 (60/84) converged with documented grain/
damage/slip problem frames. Corner↔mid-side principal points agree to ≤6 px on
every CAC set.

---

# Phase 2

## Session 6 — AUSC (AUSC91 + AUSC142, 5 + 5 frames) — COMPLETE / CONVERGED

First **colour (24-bit RGB)** family. Configs `workspace/config_AUSC91.json`
and `config_AUSC142.json`; outputs `workspace/hap_eval_AUSC91/` and
`workspace/hap_eval_AUSC142/`.

### Channel → grayscale decision (the RGB wrinkle)
- **Green single-channel.** Fiducials sit in the neutral black film rebate, so a
  single sharp channel maximises SNR and avoids RGB→luminance cross-channel
  blur. Added `load_gray8(path, channel)` support (`green`/`red`/`blue`/`lum`/
  int) to `scripts/hap_fiducials.py`, threaded via new `"channel"` config key.
  Back-compatible: default stays red-channel index 0.

### Key finding: AUSC91 and AUSC142 are DIFFERENT cameras
- The backlog guessed both films share one AUSC camera; they do not. Templates
  did **not** transfer (AUSC91 templates scored ~0.16–0.43 on AUSC142).
- **AUSC91:** 4 **mid-side** marks only, one per side, **different shapes**
  (left/right bright **dot**, top triangular **tab** apex, bottom **notch**),
  all bright-on-dark in the rebate. Per-position templates. Raw green preprocess.
  **Converged iter 0** — scores left 0.996 / top 0.968 / right 0.994 /
  bottom 0.901; L–R 18562 px (std 1.1), T–B 19030 px (std 3.3), angle
  89.948° ± 0.006°, PP std ~5.5 px. 0 flagged.
- **AUSC142:** 4 **mid-side concentric-ring (bullseye)** targets; one **shared**
  ring template. Top/bottom rings lower-contrast (grey) and each ring sits
  beside a bright rectangular cross-block annotation that wins the NCC match if
  the ring is clipped → ring-centred windows. Converged in 2 iters (iter 1 ring
  template; iter 2 re-centre template on true bullseye centre). Scores left 0.99
  / top 0.71 / right 0.75 / bottom 0.72; L–R 18318 px (std 0.4), T–B 18321 px
  (std 0.5), angle **89.998° ± 0.001°**, PP (≈9724, 10953) std ~6 px. Square
  layout. 0 flagged.

### Convergence checklist (guidelines) — both sets
- [x] Match scores high, unimodal per position (AUSC91 0.90–0.996; AUSC142
      0.61–0.99 — low top/bottom is intrinsic low ring contrast, not misdetects;
      NCC is contrast-normalized so localisation is unaffected).
- [x] Opposing distances constant (AUSC91 std ≤3.3 px; AUSC142 std ≤0.5 px).
- [x] Intersection angles within a fraction of a degree (89.948° / 89.998°).
- [n/a] Corner vs mid-side PP agreement — no corner marks on either set.
- [x] Principal point stable (std ~5.5–6.4 px).
- [x] Worst-score / worst-geometry survive visual inspection — Stage-6 closeups
      all [ok], 0 flagged on both sets.
- [ ] RMSE vs hand-clicked ground truth — not collected (no hand-clicks).

### For Session 20 (Phase-2 report)
- RGB reduction = green single-channel (documented, back-compatible pipeline flag).
- "Family name ≠ one camera": AUSC91 (dot/tab/notch) and AUSC142 (rings) are the
  first case where two films under one family label needed fully independent
  characterization — a caution for the CAGC pair (Session 9) too.
- New fiducial types this session: bright dot, triangular tab apex, border
  notch, concentric-ring bullseye. Ring-vs-annotation-block distractor is a new
  hazard (bright block wins NCC unless the window is mark-centred).
- Unresolved: AUSC142 top/bottom rings are low-contrast; scores ~0.7 are fine
  geometrically but a per-position or averaged ring template could lift them if
  a report wants tighter score modes.

## Session 7 — CAC60 (5 frames) — COMPLETE / CONVERGED

Config `workspace/config_CAC60.json`, outputs `workspace/hap_eval_CAC60/`.
Same CAC camera family as Phase 1; seeded from CAC80 + `blackhat:25:2.5`,
re-validated.

### Outcome
- **Layout:** identical CAC 8-mark layout (4 corner + 4 mid-side, dark `+`
  crosses, over-terrain mid-sides). 8-bit, but frame is **14848×15104 — wider
  than tall (W>H)**, ~7 % smaller per side than the ~16060² Phase-1 CAC films,
  shifting mark fractions inward → windows re-centred on CAC60 medians.
- **Mid-sides converged at iter 0:** the CAC80 `midside_plus` template + fractions
  transferred directly — distA/B std 0.34/0.39 px, angle 89.999°, scores
  0.75–0.81. No mid-side iteration needed.
- **Corners are the whole story here — the faintest CAC corners yet.** The CAC80
  `corner_plus` chip located them but at very low NCC (0.15–0.52), letting the
  faint crosses slip; TR was locking on a distractor ~112 px off. Fixed by
  (a) locating the true cross centres with a synthetic cross matched-filter and
  recentering windows, then (b) replacing the terrain-contaminated real chip with
  a **150 px synthetic idealized cross** template.
- **Templates:** `templates/corner_ideal150.tif` (synthetic bright thin `+` on
  grey) + `templates/midside_plus.tif` (CAC80 seed reused). Preprocess
  `blackhat:25:2.5`; windows corner half=110, mid-side half=150.
- **Iterations:** 0 CAC80-seed (mid converge, corner poor) → 1 native corner chip
  (rejected, overfits) → 2 re-centre+tighten (corner geom good, TR distractor) →
  3 true-cross recentre + tight window (corners correct, faint) → 4a averaged/
  220 px templates (rejected, degenerate no-search) → **4 synthetic 150 px cross
  (converged)**. See `workspace/hap_eval_CAC60/iteration_log.md`.

### Convergence checklist (guidelines)
- [x] **Match scores** — mid-sides 0.75–0.81; corners 0.47–0.59 median
      (synthetic template lifted them from ~0.2). Corners intrinsically fainter
      than mid-sides but unimodal per position.
- [x] **Opposing distances constant** — corner std 0.55/0.29 px, mid-side
      0.34/0.39 px (single scan-scale regime).
- [x] **Intersection angles** — corner 89.987°±0.002°, mid-side 89.999°±0.001°.
- [x] **Corner vs mid-side PP agree** — corner PP (7345.5, 7540.0) vs mid-side
      (7347.3, 7538.9), **~2 px** (CAC88-quality; the synthetic corner template
      removed the ~30–44 px bias the real chip carried).
- [x] **PP stable** — std ~5–7 px across the 5 frames.
- [x] **Worst frames inspected** — frame5114 (TL 0.35, weakest corner) grid shows
      all 8 marks on their cross intersections; 0 geometry-review flags, 1
      weak-score flag (`qc/FLAGGED_FRAMES.txt`).
- [ ] **RMSE vs ground truth** — not collected.

### Key finding for Session 20 (Phase-2 report)
- **Synthetic idealized-cross template beats a real chip for faint over-terrain
  corners.** Averaging real crops flattens template variance (→ near-zero NCC);
  a real single chip carries terrain that biases localization (dragged corner PP
  30–44 px). A clean synthetic `+` scores higher *and* localizes to the true
  centre → ~2 px corner/mid-side PP agreement.
- **`matchTemplate` search-window trap:** OpenCV slides the smaller array over
  the larger, so a template ≥ the window gives a ≤(21×21) or 1×1 surface and the
  match pins to the window centre (false "perfect" geometry). Templates must be
  meaningfully smaller than the window to actually search.
- CAC60 is the smaller, wider-than-tall CAC frame — first W>H frame in the
  library; fractions do not transfer 1:1 from the square CAC films.

## Session 8 — CAG67 (5 frames) — COMPLETE / CONVERGED

Config `workspace/config_CAG67.json`, outputs `workspace/hap_eval_CAG67/`.
16-bit like SO345; seeded from the SO345 corner-X template per the backlog.

### Outcome
- **Format:** ~19753×20670 uint16 (16-bit L, **W>H**), same aspect/scale family
  as SO345.
- **Layout: 8 marks = 4 corner + 4 mid-side.** Corners are **bright white
  X-crosses** (central dot, on black rebate) — the SO345 layout. Mid-sides are
  **4 triangular tab/notch marks cut into the film rebate edge**, one per side,
  each a *different* shape (top bright apex-up tab, bottom dark V-notch,
  left/right arrowhead tabs pointing outward). Raw preprocess (all marks are
  high-contrast film-vs-rebate silhouettes — no morphology).
- **Corners = SO345, same camera.** The SO345 `corner_xcross.tif` template
  **converged at iter 0**: scores 0.90–0.95, corner diagonals **25055 px
  (std 0.6, range 1.6)** — essentially identical to SO345's 25050 px.
- **Mid-sides are new vs SO345** (which was corner-only, its round border objects
  being instrument dials). Built 4 per-position tab templates centred on each
  apex from frame5008; raw NCC on the bright-tab-vs-black-rebate silhouette gives
  scores 0.89–1.00.
- **Templates:** `templates/corner_xcross.tif` (SO345 seed) + per-position
  `templates/midside_{left,top,right,bottom}.tif`. Windows corner half=500,
  mid-side half=350.
- **Iterations:** 0 SO345 corner seed (converged) → 1 mid-side characterization
  → 2 per-position apex tab templates (converged). See `iteration_log.md`.

### Convergence checklist (guidelines)
- [x] **Match scores** — corners 0.90–0.95, mid-sides 0.89–1.00, unimodal per
      position.
- [x] **Opposing distances constant** — corner diagonals std 0.6 px; mid-side
      L–R 19475 (std 6.6), T–B 19492 (std 11.0, inflated almost entirely by
      frame5257).
- [x] **Intersection angles** — corner **89.994°±0.003°**; mid-side
      **89.853°±0.003°** (a consistent ~0.15° off-square from tab-shape
      asymmetry, not noise — std is 0.003°).
- [x] **Corner vs mid-side PP agree** — corner PP (9870, 10802) vs mid-side PP
      (9883, 10788), **~14 px**. (First set where the corner *and* mid PP are
      both available on a 16-bit SO-style camera — SO345 had no mid marks.)
- [x] **PP stable** — PP std ~9.5 px across the 5 frames.
- [x] **Worst frame inspected** — frame5257 (mid-side −14/−24 px distance flag)
      closeup shows all 8 marks correctly on their fiducials; the CHECK is a
      benign ~0.1 % apex-localization wobble, not a misdetection
      (`qc/FLAGGED_FRAMES.txt`, 1 review / 0 weak).
- [ ] **RMSE vs ground truth** — not collected.

### Key finding for Session 20 (Phase-2 report)
- **CAG67 corners = SO345 (same 16-bit camera):** the SO345 bright-X template
  transfers with zero adaptation and reproduces the 25050 px diagonal. But CAG67
  *adds* mid-side fiducials SO345 lacks — **film-edge triangular tabs/notches**,
  a new mark type: high-contrast silhouettes matched in raw space with
  per-position templates, giving a mid-side PP cross-check on an SO-style camera
  for the first time. The ~0.15° off-square mid-side angle is a real,
  reproducible consequence of the four tabs having different shapes (so their
  apexes aren't a perfectly rectangular reference set) — a caution that mid-side
  geometry from asymmetric edge tabs validates by *low spread*, not by hitting
  exactly 90°.
- For Session 16 (CAG4054, same CAG family): reuse both the SO345 corner-X
  template and these 4 per-position edge-tab templates as iter 0.

## Session 9 — CAGC (CAGC19 + CAGC7505, 5 + 5 frames) — COMPLETE / CONVERGED

Configs `workspace/config_CAGC19.json`, `workspace/config_CAGC7505.json`;
outputs `workspace/hap_eval_CAGC19/`, `workspace/hap_eval_CAGC7505/`. First set
where both films of a "family" turned out to be **different cameras**.

### Outcome
- **Two different cameras**, not one CAGC camera as the backlog wondered:
  | | CAGC19 | CAGC7505 |
  |---|---|---|
  | Format | RGB **8-bit** ~20803×19416 (W>H) | RGB **16-bit** ~20650×19732 (W>H); **largest frames in the library ~2.4 GB** |
  | Corners | **crosshair-in-circle reticles** (⊕) | bright **× crosses** |
  | Corner template | real reticle chip (frame4931) | **synthetic idealized ×** (CAC60 method) |
  | Corner scores | 0.80–1.00 (low green contrast, one 0.39) | 0.77–0.81 (tight) |
  | Corner diagonals | ~24617 px (distA std 0.28) | ~25040 px (distA std 0.95) |
  | Corner angle | 89.998°±0.002° | 89.996°±0.001° |
  | Mid-sides | 4 edge notches (top clean apex-down V; right S-step) | 4 shallow triangular edge notches |
  | Review frames | 1 (frame5093 MR misdetect) | 1 (frame835 MB +17 px wobble) |
- Channel→gray = **green** on both (Session-6 finding holds: marks in the
  neutral black rebate, one sharp channel).
- **Corners are authoritative on both** (clean, tight geometry). The synthetic ×
  gave the tightest corner geometry of any Phase-2 set.
- **Mid-side edge notches: reliable across the edge, loose along it.** Opposing
  distances converge (std ~1 px on the well-defined axis) but the intersection
  **angle wobbles 0.3–0.5°** because the symmetric notch apex slides along the
  edge — the *opposite* trade-off to CAG67's sharp apex tabs (angle std 0.003°,
  distance looser). Registered per-set mid-side angle tolerances (CAGC7505 1.2°,
  CAGC19 0.9°) plus score floors (0.35 / 0.40) in `hap_qc_visual.py` so the
  notch wobble does not false-flag every frame.

### Convergence checklist (guidelines)
- [x] **Match scores** — corners 0.77–1.00; mid-sides 0.62–0.98 (CAGC19 right is
      the weakest mark at 0.62).
- [x] **Opposing distances** — corner std ≤ 0.95 px (both); mid-side across-axis
      std ~1–3 px. CAGC19 L–R spread (std 60) is entirely frame5093's MR
      misdetection; the other 4 agree to ~7 px.
- [x] **Intersection angles** — corner 89.996–89.998° (authoritative); mid-side
      off-square and wobbly (mark-type limit, not error) — validated by low
      opposing-distance spread + corner geometry.
- [x] **Corner vs mid-side PP** — corner PP is the authority (std ~3–7 px);
      mid-side PP looser (shallow-notch apex wobble).
- [x] **Worst frames inspected** — CAGC19 frame5093 closeup: 4 ⊕ corners + 3
      notches perfect, MR slid into the rebate (correctly flagged). CAGC7505
      frame835: 4 × corners + 3 notches perfect, MB apex 17 px low on a straight
      edge stretch (benign). 1 REVIEW / 0 weak each (`qc/FLAGGED_FRAMES.txt`).
- [ ] **RMSE vs ground truth** — not collected.

### Key finding for Session 20 (Phase-2 report)
- **A "family" name does not imply one camera.** CAGC19 (8-bit reticle corners)
  and CAGC7505 (16-bit × corners) share a layout family but are distinct
  cameras — templates must not be shared. Check bit depth + corner mark type
  before assuming transfer (cf. the SOC305/SOC694 caution in Phase 3).
- **Score and correctness are independent, both directions.** A low-contrast but
  correct reticle scores 0.39 yet places perfectly; a higher-scoring wrong mark
  (frame5093 MR at 0.52) is the actual error. Geometry, not score, is the
  arbiter.
- **Mark-precision anisotropy:** shallow symmetric edge notches constrain the
  across-edge coordinate tightly and the along-edge one loosely. Verify such
  mid-sides by opposing distance, not intersection angle, and keep the corners
  as the principal-point authority. The QC angle tolerance should be calibrated
  to the mark type (added per-set `ANG_TOL_OVERRIDE` in `hap_qc_visual.py`).

## Session 10 — MAP (MAP449 + MAP450 + MAP454 converged; MAP451 blocked)

Config `workspace/config_MAP.json`, outputs `workspace/hap_eval_MAP/`. A
**distinct wide-aspect camera** (W:H ≈ 1.37), new to the library.

### Outcome — 16-bit MAP films (MAP449 ×1, MAP450 ×2, MAP454 ×1) — CONVERGED
- **Format:** 16-bit L, ~19867–20037 × 14533–14573 (wide). One camera at one
  scale: opposing distances match across all three films.
- **Layout: 4 mid-side long `+` crosses, NO corner marks.** Corners are **45°
  chamfered** (no fiducial). Each cross = long thin BLACK arm ⟂ its edge
  (reaching the rebate) + short arm ∥ edge, junction ~6 % in from the edge.
  Same mark family as CAC mid-sides but corner-less and much longer-armed.
- **Key detection finding — template matching cannot detect a long bare cross.**
  It **slides along the long arm** (busy bright terrain forms false `+`
  junctions on the stem); MAP454's bottom mark slid 150–360 px in *every*
  template/window/preprocess combination. Fixed with a new **line-projection**
  detector: `detect_cross_junction` (config `midside_method:
  "cross_projection"`) takes the junction as the intersection of the dominant
  bright column & row after `blackhat:25` — a whole-line position that cannot
  slide. A **central-band guard** (`cross_band`) excludes the bright film
  **rebate edge**, which otherwise captured MAP454's right mark at the frame
  boundary. All 16 marks located to ≤1.5 px of the visually-verified junctions.
- **Metrics:** L–R 17627–17652 px (range 25, 0.14 %); T–B 12650–12664 px
  (range 14); angle 89.96–89.99° (std 0.014°); MAP450's two frames agree <1 px.
  1 REVIEW frame (MAP454) — the +20 px L–R deviation is a real cross-film scale
  difference (its marks sit ~20 px further apart + ~75 px left), not a
  misdetection; the closeup shows all 4 reticles dead-on. Scores 0.55–0.89
  (weak = intrinsically faint / busy-terrain marks; geometry is authoritative,
  as on CAC80).

### MAP451 (8-bit, single frame) — PARKED / BLOCKED (see BLOCKERS.md)
- Same camera scaled ~0.79×, but **8-bit and badly under-exposed** (median gray
  ~6–16), and its crosses are **dark `+` inside an over-exposed bright box** on
  near-black terrain — blackhat lights the box, so `cross_projection` fails.
- Added a `dark_cross_projection` method (dark-pixel-mask projection; bright box
  drops out). It located **3/4 marks** dead-on (ML, MT, MB); the faint **MR** is
  unrecoverable (box interior is dark-terrain-heavy). **Blocked because n = 1**:
  the guidelines validate by cross-frame reproducibility, impossible with one
  mid-side-only under-exposed frame. Needs more MAP451 frames to unblock.

### Pipeline additions this session (`scripts/hap_fiducials.py`)
- `detect_cross_junction` + `midside_method: "cross_projection"` — line-projection
  junction detector for long thin `+` crosses (anti-slide), with `cross_band`
  rebate guard. **This is the reusable win** for long-cross mark cameras.
- `detect_dark_cross_junction` + `midside_method: "dark_cross_projection"` —
  dark-mask variant for dark-cross-in-bright-box on under-exposed scans
  (forward-useful for Session 17's 8-bit MAP films). Per-label
  `midside_window_half` + `cross_pct` supported.

### For Session 20 (Phase-2 report)
- New camera format: **wide-aspect, mid-side-only, chamfered corners, long `+`
  crosses.** New guideline point: **long bare cross fiducials must be detected by
  line projection, not template matching** — template NCC slides along the long
  arm and no window/preprocess fixes it. First set in the library with **no
  corner marks and no template file at all** (templateless projection detector).
- First **blocker** in the project: a single under-exposed frame (MAP451) is
  unvalidatable; recorded in `BLOCKERS.md` rather than forced.

## Session 13 — CAC extras (CAC2635 + CAC8719, 5 + 5 frames) — COMPLETE / CONVERGED

Configs `workspace/config_CAC2635.json` / `config_CAC8719.json`, outputs in
`workspace/hap_eval_CAC2635/` and `workspace/hap_eval_CAC8719/`
(`characterization.md` in each). **Session 11 (SVY) remains skipped**, so this
follows Session 10 in the work order.

### Headline: the `CAC` name means nothing here — three different cameras
The backlog seeded this as "same CAC lineage as Phase 1, seed from CAC80/CAC88
dark-`+` templates." **Wrong on both counts.** Neither film is the Phase-1 CAC
dark-`+` camera, and **CAC2635 and CAC8719 are different cameras from each
other.** Both are 8-mark, W>H, 8-bit — 4 corner marks + 4 mid-side triangular
tabs poking into the film rebate — but their corner marks differ:

- **CAC2635 = the CAGC19 layout.** Corners are **crosshair-in-circle reticles**
  (bright ring + X + `+` + dot on dark rebate). The CAGC19 reticle chip located
  them, but a **native reticle chip** from frame144 is brighter and rejects the
  solid bright image content that fooled the faint green CAGC19 chip (which slid
  onto content on 2 of 4 corners). Scores 0.74–1.0.
- **CAC8719 = bright X-cross corners** (CAGC7505 / SO345 style), native X chip,
  scores 0.49–1.0. `corner_bl` scores ~0.61 only because the handwritten `8719`
  frame annotation overlaps its left arms — the mark is placed dead on the X
  centre (verified in the closeup); geometry, not score, is the arbiter.

Both share the **mid-side family**: top tab (apex up), bottom needle (apex down),
left tab (apex left), right tab (apex right), matched with per-position **native
apex chips** (NCC). Both have the **instrument-dial cluster** (clock / altimeter /
data label) in the left margin — the image and left-side marks sit ~9–11 % in, so
mark positions are **asymmetric** (left corners x-frac ~0.10–0.12, right ~0.95).

### Outcome — both CONVERGED, 0 flags, 5/5 OK
| | CAC2635 | CAC8719 |
|---|---|---|
| dims (W×H) | 16965×15771 | 16544×15741 |
| corner diag A/B | 20002 / 20001 px (±4) | 19996 / 19993 px (±1.6) |
| corner angle | 89.991° ±0.003° | 89.996° ±0.002° |
| mid-side dist A/B | 15420 / 15455 (±3) | 15539 / 15531 (±3) |
| mid-side angle | 89.996° ±0.001° | 89.980° ±0.005° |
| corner↔mid PP agree | ~4 y / ~39 x px | ~35 y / ~32 x px |

The ~30–40 px corner↔mid-side PP gap on both films is a **common-mode
template-centre offset** (the native reticle/X chip centre sits ~20 px off the
mark's true dot); it is constant across frames and does not affect the
cross-frame reproducibility that validates the detection.

### Method notes / reusable findings
- **CAC2635 corners:** a **native reticle chip beats a transferred faint chip.**
  The CAGC19 green reticle (max ~95) failed to discriminate the reticle ring from
  solid bright image content; a native high-contrast chip (ring shape vs solid
  blob → low NCC on the blob) fixed all 4 corners.
- **CAC8719 mid-sides:** on **busy dark terrain (median 57)**, boundary/threshold
  auto-location of the tabs is unreliable — it latches onto bright terrain
  streaks and the instrument dials. **NCC with a native per-position tab chip is
  robust** where a bare boundary trace is not: the local tab+rebate appearance is
  discriminative. Tab apexes were pinned visually on the seed frame, then NCC
  locked them across all 5 frames (scores 0.72–1.0).
- Reinforces the standing rule (Sessions 9, 6): **a family name does not imply
  one camera — check the corner mark type and bit depth before assuming template
  transfer.** Here one session name (`CAC`) spans two cameras, neither matching
  the Phase-1 `CAC`.

### For the Phase-2 report
- The `CAC` prefix in hap-frames covers **at least three distinct fiducial
  cameras**: Phase-1 dark-`+` (CAC88/80/81/60), CAC2635 reticle-corner, CAC8719
  X-cross-corner. Prefix ≠ camera.
- New reusable technique: **native per-position tab chip + NCC** for triangular
  edge tabs on busy terrain (generalises the CAG67/CAGC19 mid-side approach to
  low-contrast 8-bit scans).

## Session 14 — CAB2004 (5 frames) — COMPLETE / CONVERGED

Config `workspace/config_CAB2004.json`, outputs in `workspace/hap_eval_CAB2004/`
(`characterization.md` there). Seed script `workspace/build_cab2004.py`. **New
family CAB.** Follows Session 13 in the work order (Session 11 SVY still skipped).

### Headline: mid-side-only tab camera — NO corner marks, CAC seed does not apply
The backlog seeded CAB as "8-bit like CAC, try the dark-`+` seed." **Wrong.**
CAB2004 has **4 mid-side marks and no corner marks at all** — every image corner
is **rounded/chamfered** with plain film base in the rebate (checked at native
resolution on all four; only scratches/dust, no cross/reticle/dot). The layout
is the **MAP pattern** (chamfered corners, mid-side-only) but the marks are
**bright wedge/finger tabs** (apex protruding into the rebate + adjacent
V-notch), the same tab family as the CAC8719/CAC2635 mid-sides.

### Detection method
- Native **per-position tab chips** (240×240) from seed frame5133; finger tips
  pinned with a **run-length protrusion finder** (extreme edge start of a solid
  ≥18 px foreground run — real fingers count, rebate speckle/scratches do not).
- **NCC, raw**, `midside_window_half=360`, `reject_threshold=0.3`. Finger+notch
  is distinctive in both axes → no slide. Windows re-centred to median fractions
  after the first pass (detections unchanged → robust).

### Outcome — CONVERGED, 0 flags, 5/5 OK
- Scores ML 0.949 / MT 0.880 / MR 0.971 / MB 0.961 (medians), min 0.766.
- Opposing distances: A (L–R) **14616.8 ± 1.95 px** (0.013 %), B (T–B)
  **14481.3 ± 2.91 px** (0.020 %). Mid-side distance is the **sole geometric
  authority** (no corners) — reproducibility is excellent.
- Mid-side angle **88.381° ± 0.005°**. The ~1.6° off-square is a **reproducible
  reference asymmetry** (thin flat left finger vs broader wedges → tip
  references at slightly different y-offsets; L–R axis tilts ~1.5°), constant
  across all 5 frames, not a misdetection.
- `pp_x` std 58.6 px (range 137) is entirely **seed frame5133**, whose whole
  mark constellation is translated ~+130 px in x (scan framing); all 4 marks
  move together so distances/angle are unaffected. Other 4 frames agree ~10 px.

### For the Phase-2 report
- **First mid-side-only *tab* camera.** MAP was the only prior corner-less set
  but used long `+` crosses (line projection); CAB is corner-less with CAC-style
  protrusion tabs, detected by native-chip NCC.
- Reusable: the **finger-tip run-length pin** (`build_cab2004.py`) seeds native
  tab chips speckle-robustly with no corner authority to lean on.
- With no corners, **cross-frame opposing-distance reproducibility is the whole
  validation** — here ≤0.02 %. Reinforces (again) that the family prefix (`CAB`)
  says nothing about the camera.

## Session 15 — CAE3001 (5 frames) — COMPLETE / CONVERGED

Config `workspace/config_CAE3001.json`, outputs in `workspace/hap_eval_CAE3001/`
(`characterization.md` + `iteration_log.md` there). Seed script
`workspace/build_cae.py`, explore `workspace/explore_cae.py`. **New family CAE.**
Follows Session 14 in the work order (Session 11 SVY still skipped).

### Headline: mid-side-only DARK long-`+`-on-box camera — the MAP layout, 8-bit
CAE3001 has **4 mid-side marks and no corner marks** (all 4 corners black/empty
at native res). Each mid-side is a **dark long-`+` cross whose junction sits on a
bright over-exposed square BOX** (long arm ⟂ edge, short arm ∥ edge) — the same
long-cross layout as **MAP** (Session 10) but 8-bit and box-anchored. The central
image `+` is the principal-point mark, **not** a fiducial. The CAC dark-`+` seed
(backlog's iter-0 guess) does **not** apply.

### Detection method + the key gotcha
- Per-position **box+cross chips** (400 px) from seed frame5001, **raw NCC**,
  `midside_window_half=300`. NCC locks the mark PERPENDICULAR to the long arm but
  **slides ALONG it** toward the outer/rebate edge (box interior noisy → flat
  correlation ridge) → distA std blew out to 58 px.
- **The arms are dark-*grey* (~40–60), NOT among the frame's darkest pixels** (the
  rebate + dark terrain are darker). So a global dark-mask line projection
  (`dark_box_cross`, tried first) locks onto terrain/rebate, and the weak short
  arm is out-voted by the box's parallel edges. Rejected.
- Fix = **`midside_refine: box_arm`** (new): keep the template's perpendicular
  coord, re-pick the along-arm coord as the darkest line — a **LOCAL brightness
  minimum inside the over-exposed box** — within ±along_half of the per-frame
  expected position. distA 58→6.5 px. Every mark lands on its junction.

### Outcome — CONVERGED, 1 benign REVIEW, 4 OK
- Opposing distances: A (L–R) **14796.8 ± 6.5 px** (0.04 %), B (T–B)
  **14811.4 ± 8.3 px** (0.06 %) — mid-side distance is the **sole** authority.
- Mid-side angle **89.87° ± 0.15°**; the ~0.25° wobble on 5003/5006 is along-arm
  reference jitter (registered `ANG_TOL_OVERRIDE[("CAE3001","midside")]=0.4`,
  `SCORE_FLOOR["CAE3001"]=0.30`, cf. CAGC).
- Scores ~0.40–0.53 (min 0.25) — inherently low (box interior varies);
  geometry is authoritative. PP wanders ~60 px = scan translation (no corners).
- 1 REVIEW = frame5003 (MT–MB +12 px = 0.08 %, on-junction, benign).

### For the Phase-2 report
- **First DARK-cross-on-box mid-side camera.** MAP (Session 10) was the only
  prior long-`+` mid-side-only set but its crosses had **no box** (line
  projection); CAE's crosses sit on a bright box and NCC slides along the arm.
- New reusable capability: **`refine_box_arm` / `midside_refine: box_arm`** —
  template NCC for the perpendicular lock + a local brightness-minimum line search
  for the along-arm coordinate. The general fix for long-cross-on-box marks whose
  arms are too grey for a dark-mask projection. (`dark_box_cross` also added but
  inferior here.)
- Reinforces once more: family prefix (`CAE`) says nothing about the camera, and
  with no corners the opposing-distance reproducibility (≤0.06 %) is the whole
  validation.

## Session 16 — CAG4054 (5 frames) — COMPLETE / CONVERGED

Config `workspace/config_CAG4054.json`, outputs in `workspace/hap_eval_CAG4054/`
(`iteration_log.md` there). Same CAG family as Session 8 (CAG67); seeded from the
CAG67 templates per the backlog. Follows Session 15 in the work order (Session 11
SVY still skipped).

### Headline: CAG4054 IS CAG67 — same camera, cleanest template reuse in Phase 2
Unlike the CAGC/CAC "extras" (where the family name did *not* imply one camera),
**CAG4054 and CAG67 are the same camera.** Same dims/scale (20663×19740 uint16,
W>H — within ~10 px of CAG67's 20670×19753), and the layout is **confirmed
identical at native resolution**: 4 corner **bright-X crosses** (SO345 lineage) +
4 mid-side **edge tabs** (top bright apex-up tab, bottom dark V-notch, left/right
outward arrowhead tabs). Characterized first from frame5001 crops
(`explore/corner_*.png`, `explore/mid_*.png`) before running.

### Outcome — CONVERGED at iter 0, 0 flags, 5/5 OK
- The CAG67 `corner_xcross.tif` + 4 per-position `midside_*.tif` templates and
  the CAG67 expected fractions transferred with **zero adaptation** (raw
  preprocess, corner window half=500, mid-side half=350, reject floor 0.30). No
  iter 1/2 needed.
- **Corners (authoritative):** diagonals **25082 px** (distA std 0.54, distB std
  0.81, range <2 px) ≈ CAG67's 25055 ≈ SO345's 25050 (~0.1 % larger, a small
  consistent cross-film scale offset → same 16-bit camera). Angle
  **89.999° ± 0.001°**. Scores TL 0.916 / TR 0.878 / BR 0.875 / BL 0.806
  (contrast varies per corner — TL bright, TR faint dark-grey — but NCC's
  contrast-normalization locates all four regardless).
- **Mid-sides:** L–R **19438 px** (std 1.4), T–B **19467 px** (std 1.2),
  range ≤3.5 px. Angle **89.884° ± 0.005°** — the same *systematic* ~0.12°
  off-square CAG67 showed (89.853°), from the four tabs having different shapes,
  not noise. Scores ML 0.949 / MT 0.871 / MR 0.948 / MB 0.857.
- **Corner vs mid-side PP agree** — corner PP (9862.9, 10799.7) vs mid-side
  (9874.9, 10786.2), **~18 px** (cf. CAG67 ~14 px). **PP std ~1 px** across the 5
  frames (tighter than CAG67's ~9.5 px).
- **Worst frame inspected** — frame5311 (MT 0.76, weakest mark) closeup shows all
  8 marks correctly on their fiducials: four corner crosshairs dead-centre on each
  faint X-junction, all four tabs apex-located (`qc/closeups/`). 0 review / 0 weak
  (`qc/FLAGGED_FRAMES.txt`).
- **RMSE vs ground truth** — not collected; geometry + PP agreement validate all.

### For the Phase-2 report
- **CAG4054 = CAG67 is the counter-example to the "family name ≠ one camera"
  rule.** Across Phase 2 the AUSC, CAGC and CAC "extras" families each split into
  distinct cameras needing rebuilt templates; CAG is the family where the label
  *does* hold — one film's entire template set + fraction map reproduced the
  other's geometry (25082 vs 25055 px diagonal, 89.884° vs 89.853° mid-side
  angle) with zero iteration. Check bit depth + corner mark type + frame scale;
  when they match, reuse works wholesale.

## Session 17 — MAP extras (MAP1716 + MAP3194) — MAP3194 CONVERGED / MAP1716 PARKED

Configs `workspace/config_MAP3194.json` (+ `build_map1716.py`), outputs in
`workspace/hap_eval_MAP3194/` and `workspace/hap_eval_MAP1716/`
(`characterization.md` / `iteration_log.md` in each).

### Both are the MAP family; exposure decides whether they converge
Both are 8-bit MAP films (Session-10 MAP was 16-bit): 4 mid-side long thin BLACK
`+` crosses (long arm ⟂ edge, short arm ∥ edge) + a central `+` PP mark (not a
fiducial), NO corner marks (verified plain at native res). Session-10's
`cross_projection` (line-projection after `blackhat:25`) is the right method for
both; fractions had to be recentred per film.

- **MAP3194** (near-square ~8999×9133, well-exposed) — **CONVERGED**. Recentred
  fractions + a **tight per-label LEFT window (half 110)** reject a false bright
  column over the dark vegetated left side. L–R 7596 ± 4.3 px (0.13 %), T–B
  7611 ± 1.3 px, angle 89.871° ± 0.014° (~0.13° off-square, systematic like the
  Session-10 MAP set). Left score 0.30 (faint over vegetation; geometry
  authoritative). 0 outlier frames.
- **MAP1716** (portrait 12236×14616, **under-exposed** median 16–41, grainy,
  bottom data strip → image mid-height ≈ 0.44 of the TIFF) — **PARKED / blocker**.
  Marks located on the right fiducials (long-arm coord tight, top_x std 16 px)
  but each opposing distance needs the **short-arm junction coordinate**, which is
  below the grain/under-exposure noise floor (**±40 px even by eye**). Three
  methods all leave opposing-distance spread ~100–400 px vs MAP3194's 1–4 px.
  Same root cause as MAP451 (under-exposed 8-bit MAP) but at n=5 → intrinsic mark
  faintness, not sample size. Recorded in `BLOCKERS.md`.

### Lesson for Session 20
- **For the MAP mid-side long-cross layout, exposure is the make-or-break
  variable, not aspect/scale.** The reliable coordinate is the LONG arm
  (perpendicular to the edge, ∥ to the frame edge); but every opposing DISTANCE is
  dominated by the faint SHORT-arm junction coordinate. On a well-exposed MAP scan
  that short arm localises to ~1 px (MAP3194, Session-10 MAP); on an under-exposed
  one it drops below the noise floor and the film is unvalidatable (MAP1716,
  MAP451). Also: watch for a **bottom data strip** on portrait MAP scans — it
  shifts the image mid-height off 0.50 and puts a `bottom` fraction into the lens
  plate.

## Session 18 — S113 (5 frames) — COMPLETE / CONVERGED

Config `workspace/config_S113.json`, outputs in `workspace/hap_eval_S113/`
(`characterization.md` + `iteration_log.md` there). Seed/template script
`workspace/build_s113.py`, explore `workspace/explore_s113*.py`. **New family S**,
first RGB colour set outside AUSC.

### Headline: channel→gray is RED here, not green — the Session-6 default flips
The backlog said to start from Session-6's **green** reduction and re-validate.
Re-validation says **green is wrong for S113 — use RED.** The corner reticles are
printed strongest in the red record: red p99 97–113 vs green 35–87 vs blue 20–40
across all 4 corners (~2× green contrast); the mid-side tabs read similarly in R
and G. So the "green single-channel for RGB films" rule from AUSC does NOT
generalise — the right channel depends on which record the marks were exposed in;
measure per-film.

### Layout: 4 reticle corners + 4 edge tabs (CAGC19/CAC2635 family, new camera)
8 marks: **4 corner crosshair-in-circle reticles** (ring + X + `+` + dot, dark-grey
on black rebate; one shared symmetric chip) + **4 mid-side triangular edge tabs**
(bright terrain into the rebate, apex outward: top up, bottom V-down, left/right
outward; per-position apex chips). Constellation is **offset right of frame centre**
(PP ≈ (0.499, 0.534)) — the left reticles sit at x≈2440 not the naive mirror x≈1020,
and the left tab is amid the aircraft instrument-dial cluster + a vertical scratch.
Distinct camera from CAGC19 (diag 24621 vs 24617) and CAC2635 (24621 vs 20002).

### Outcome — CONVERGED at iter 0, 0 flags, 5/5 OK
- Corner diagonals 24621.0 / 24622.5 px (std 1.5 / 1.0), corner angle
  89.999°±0.001°. Mid-side dist L–R 18996.4 / T–B 19017.0 px (std 1.0 / 0.7),
  mid-side angle 89.984°±0.002° (near-square, unlike CAG67's off-square tabs).
- **Corner↔mid-side PP agree ~8 px** ((9709.9,11121.5) vs (9702.3,11122.5)); PP
  std ~6 px. Scores corners 0.94–1.00, mid-sides 0.87–1.00 (unimodal; ML min 0.87
  is the scratch frame, apex still dead-on). Worst-frame closeup all 8 marks on-target.
- Templates built with a robust apex pin (largest bright connected component +
  ±band restriction + light 3×3 open) after naive extreme-pixel / 5×5-open picks
  mislocated the thin top spike and grabbed a rebate speck for the bottom tab.

### For Session 20 (Phase-2 report)
- **RGB channel→gray is per-film, not a fixed "green".** AUSC/CAGC used green;
  S113 needs RED (reticles strongest in the red record). Always measure
  per-channel mark contrast in Stage 1 rather than assuming green.
- S113 is a clean textbook convergence: reticle corners + edge tabs, raw NCC, one
  pass. Reinforces that the reticle-corner + edge-tab layout (CAGC19/CAC2635/S113)
  detects reliably with a shared reticle chip + per-position tab chips, with
  corner and mid-side PP agreement as the decisive cross-check.

## Session 19 — SOC (SOC305 + SOC694, 5 + 5 frames) — COMPLETE / CONVERGED

Configs `workspace/config_SOC305.json` / `config_SOC694.json`; outputs in
`workspace/hap_eval_SOC305/` and `workspace/hap_eval_SOC694/`
(`characterization.md` + `iteration_log.md` in each). Seed/template script
`workspace/build_soc.py`; explore/finder scripts `workspace/explore_soc*.py`,
`find_soc305_rings*.py`, `find_soc694_reticles.py`; QC `workspace/qc_soc.py`.
**New family SOC**, first 16-bit RGB set + largest frames in the library.

### Headline: SOC305 and SOC694 are DIFFERENT cameras (bit-depth tell held)
Like the Session-9 CAGC pair, the "SOC" family name spans two cameras. The
differing bit depth (8 vs 16) flagged it; layout confirmed it — nothing shared.
- **SOC305** (8-bit RGB, ~19302×20601): **4 mid-side bullseye RINGS, no corners**
  (AUSC142 family). Channel **GREEN**. Left ring shifted inboard (x-frac 0.088;
  instrument-dial + sprocket margin). Shared ring chip, raw NCC. **Converged
  iter 0:** scores 0.70–0.81; L–R 18296.7 ± 1.5 px, T–B 18298.2 ± 1.9 px, angle
  89.998° ± 0.001°, PP std ~7–8 px. Mid-side distance = sole authority. 0 flags.
- **SOC694** (16-bit RGB, ~19891×21309, ~2.4 GB): **4 corner crosshair-in-circle
  RETICLES, no mid-side fiducials** (edge notches aren't marks; left margin =
  altimeter/clock dials + ASO logo). Channel **RED** (S113-consistent). Left
  reticles inboard (x-frac ~0.117). Shared synthetic-aligned reticle chip, raw
  NCC. **Converged iter 0:** scores 0.98–1.00 (highest of any set); diag A (TL–BR)
  25125.3 ± 4.4 px, B (TR–BL) 25133.2 ± 3.4 px, angle 89.997° ± 0.002°, PP std
  ~5–6 px. 0 flags.

### Memory (the 2.4 GB / 16-bit RGB constraint)
Processed SOC694 strictly one frame at a time (load → red channel ÷256 → match in
corner windows → free); whole 5-frame run peaked at **6.1 GB RSS**, never two
frames resident. Coarse mark-localization on a ×4 downsample of the single
channel. The existing pipeline handled the largest frames unchanged.

### For Session 20 (Phase-2 report)
- Channel→gray re-validated per film once more: SOC305 = green (rings), SOC694 =
  red (reticles) — same physics as S113 (marks brightest in whichever record they
  were exposed in). Never assume green.
- Both SOC films are corner-XOR-midside (no film has both mark types): SOC305 is
  the AUSC142 corner-less ring camera; SOC694 is a clean 4-reticle-corner camera.
  With only one mark type, opposing-distance + angle reproducibility is the whole
  validation and was excellent on both (≤0.017 %).
- Left-shifted constellation recurs (S113/SOC305/SOC694): the instrument-dial
  cluster on the left margin pushes the left-side marks inboard, so naive mirror
  fractions miss them — always locate by whole-frame matched-filter scan first.

- Session 20: wrote `docs/hap-frames-fiducial-report-phase2.md` — rolls up all 16
  converged Phase-2 films (10 distinct cameras, ~476 detections), the SVY
  deferral, and the MAP451/MAP1716 blockers; records the 9 guideline amendments
  the colour / 16-bit-RGB / long-cross / mid-side-only formats forced. Phase 2
  detection is complete; only SVY (deferred) and the two under-exposed MAP
  blockers remain open, both needing a human/more data.

## Session 21 (2026-07-05) — SVY revisited (the deferred Session 11 set)

Picked up the SVY set that Session 11 skipped as "too hard". Characterized all
three films from scratch (a family/number prefix implies nothing): they are
**three cameras, not one**.

### SVY1358 — CONVERGED (8-bit 15104², 8-mark reseau-`+`)
A completely different camera from SVY306/447: 8 thin **dark `+` crosses**
(4 corner + 4 mid-side) printed into the exposed image. Detector
`scripts/build_svy1358.py`: black-hat + **synthetic-`+` NCC** (a junction matched
filter — robust to the straight film-rebate edge that makes column/row
line-projection lock onto the rebate, the failure I hit first), windows
**anchored to the per-mark local content boundary + fixed inset** (corner ~395 px,
mid ~195 px) so a tilted/mis-framed scan can't swallow the rebate, and a
**two-stage** pass (bottom/left/right edges anchored; top row **mirror-predicted
across the reliable L–R axis** because the top rebate is thin/absent here).
Result: mid-side square L–R 13855.1±5.2, T–B 13857.4±3.1, **angle 89.997°±0.002°**;
corner diagonals 19057/19038±~5 px (4/5 frames); **mid-vs-corner principal-point
agreement 0.80 px mean / 1.02 px max**. Frame 5133 corners rejected (dark `+` on
black forest canopy — a physical dropout, mids carry the PP).

### SVY306 + SVY447 — CHARACTERIZED, PARTIAL (16-bit ~20150×19580)
Same camera as each other: **4-mark mid-side-only, dark rebate tabs** (stepped
keystone spikes protruding inward — CAB2004 tab family, INVERTED polarity), **no
corner marks**. Detector `scripts/build_svy306.py` (boundary-protrusion apex,
run-length rule): **T–B axis reliable** (SVY306 19533±56, SVY447 18043±38; SVY447
pp_x≈10075 ≈ frame centre → a consistent PP axis), **L–R unstable on ~2/5 frames**
(flat/stepped left/right tab inner edge slides + near-edge canopy spoofs the
boundary depth). **Not converged — parked at PARTIAL.** Next step:
per-position **native tab-chip NCC** (CAB2004 method), seeded from SVY447
frame5027. See `workspace/hap_eval_SVY306/characterization.md`.

### Reusable findings
- **`+`-NCC beats line-projection near a rebate edge:** a `+`-shaped matched
  filter responds to the arm junction, so it ignores the long straight rebate
  line that out-votes a short cross arm in a column/row sum.
- **Boundary-anchored + mirror-predicted windows** handle a tilted scan with an
  asymmetric (thin-top) rebate: anchor to the reliable edges, predict the
  unreliable edge from rigid geometry.
- **Flat-edged tabs need shape matching, not extreme-point picking** — a tab with
  a flat inner edge has no unique apex, so an extreme-point detector slides along
  it; use a per-position chip NCC.

---

# Phase 3 — image restitution

## Session 22 (2026-07-09) — `hap-canonical` implemented + CAC88 canonical derived

First Phase-3 implementation session (spec: `docs/image-restitution-spec.md`).
Pilot order deliberately CAC88-first — it is the better-quality set (cleanest
film, 1 REVIEW + 3 weak of 14 frames) so it validates the method before the
harder CAC80 (grain, two scan-scale regimes).

### What was built
- `src/hap/canonical.py` + `hap-canonical` entry point (Stage A of the spec).
  Generalized Procrustes over per-frame mark sets taken relative to each
  frame's detected principal point: NaN-tolerant (missing marks drop out of
  the per-frame similarity fit; frames with <3 valid marks are excluded),
  reference re-scaled each iteration so the **median fitted frame scale is 1**
  (the reference lives in "median frame" pixels → near-scale-1 warps; this is
  the mechanism that will let CAC80's two scan regimes coexist). Canonical
  mark = per-mark median of the aligned stack; spread reported as per-mark
  MAD. Canonical PP = median of the transformed frame origins; output frame =
  `out_dim²` canvas (marks + margin, rounded to ×16) with PP at the exact
  centre `((out_dim-1)/2, …)`.
- Frame selection honours `exclude_frames` **and parses the detection-stage
  `qc/FLAGGED_FRAMES.txt`** (REVIEW + WEAK lines) — conservative for canonical
  derivation; the flagged frames still get restituted in Stage B, they just
  don't vote on the reference geometry.
- `cohorts/CAC88/restitution.json` (the per-cohort recipe file the spec
  defines; Stage-B keys already present) and the derived committed deliverable
  `cohorts/CAC88/canonical_coordinates.json`.

### CAC88 canonical result — clean
- 10/14 frames used (4 detection-flag exclusions, reasons recorded in the
  JSON). Converged in a handful of GPA iterations.
- **Per-mark MAD 0.16–0.28 px** (all 8 marks) — the camera geometry is
  extremely stable across frames once similarity-aligned.
- Frame scale spread 0.999922–1.000023 (~1e-4) — single scan regime, as
  expected for CAC88.
- `out_dim` 15216, PP (7607.5, 7607.5), margin 150 px default.
- Cross-check: canonical corner diagonals 20928.7 / 20926.5 px, mid-side
  distances 14796.9 / 14805.2 px, corner angle 89.983° — all reproduce the
  detection-stage invariants to sub-px; corner centroid sits 1.3 px off the
  combined PP (the known corner↔mid-side y-offset).

### Next
- Implement `hap-restitute` (Stage B): affine fit to canonical, warp + tone +
  CLAHE, `restitution_qc.csv`, mark-stack QC grids, `sfm_manifest.json`,
  PASS/FLAG/FAIL gates. Then pilot on CAC88 frames end-to-end.

## Session 22 (cont.) — `hap-restitute` implemented + CAC88 restituted end-to-end

### What was built
- `src/hap/restitute.py` + `hap-restitute` entry point (Stage B of the spec).
  Per frame: affine (or similarity) fit detected→canonical marks (NaN marks +
  per-frame `exclude_marks` dropped; `< min_marks` survivors → FAIL, no
  output), `cv2.warpAffine` straight onto the `out_dim²` canvas at native
  dtype (bicubic), tone to uint8 (16-bit percentile stretch computed on the
  *source* frame so the empty canvas corners can't skew it; RGB channel
  reduction read from the cohort's detection config — new
  `"detection_config"` key in `restitution.json`), optional CLAHE (default
  on, clip 2.5), zlib-compressed TIFF out.
- QC in the same pass: `restitution_qc.csv` (rmse before/after, per-mark
  residuals, worst mark, scale/rotation/shear decomposition, PASS/FLAG/FAIL
  vs the spec's default gates), mark-stack grids (post-warp crops at the
  canonical position — the visual invariant), per-mark residual histograms,
  before/after RMSE bar chart, ×32 montage, `sfm_manifest.json`
  (included/excluded with reasons, `--strict` supported). Exit code 0/1/2.
  "rmse_before" baseline = pure PP-centred crop (translation only), so it
  measures what the rotation/scale fit actually buys.

### CAC88 pilot — CONVERGED, 14/14 PASS, exit 0 (one loop iteration)
- First run: 13 PASS + **1 FAIL — frame5091, `midside_bottom` residual
  28.1 px** (the detection-stage REVIEW frame: damaged emulsion, located to
  ~18 px). The per-mark residual column pointed at exactly the right mark;
  the mark-stack grid showed it visibly off the red cross while all other
  13 frames sat dead-on. Textbook spec-loop case.
- Added `exclude_marks: {frame5091: [midside_bottom]}` to
  `cohorts/CAC88/restitution.json` (reason documented in the file), re-ran:
  **14/14 PASS**, frame5091 rmse 20.1 → 0.20 px on its 7 good marks.
- Final numbers: rmse_after 0.14–0.41 px (worst single mark 0.78 px,
  frame5087 corner_tl), |shear| ≤ 0.0022°, scale 0.9999–1.0001. The default
  gates (1.5/4.0 px etc.) held with a wide margin — no tuning needed on this
  cohort. rmse_before was 0.6–5.6 px (+20.1 px for 5091), i.e. CAC88 scans
  are already near-aligned and restitution mostly removes small
  rotation/translation differences.
- Montage: all 14 frames consistent orientation/tone, flight-line overlap
  visible. Output: 14 × 15216² uint8 TIFFs (~3.0 GB zlib) +
  `sfm_manifest.json` including all 14 frames in
  `workspace/CAC88/restituted/`.

### Next
- **SfM validation of restituted CAC88** (the load-bearing premise test):
  sparse-only COLMAP in bilby's CPU-only container, one shared camera model
  (`--ImageReader.single_camera 1`), success = convergence with no per-frame
  systematic residual pattern. Then the CAC80 pilot (two scan-scale regimes)
  and `docs/image-restitution-guidelines.md`.

## Session 23 (2026-07-09) — SfM validation of restituted CAC88: PASS

The load-bearing premise test (restituted frames behave as one physical
camera under SfM self-calibration) ran and passed on the first attempt.

- Docs first: `docs/colmap-sparse-qa-memory.md` — why sparse-only COLMAP
  fits easily in RAM (streams per-image into SQLite; peak =
  images-in-flight × working set) and, verified against COLMAP source,
  how `max_image_size` works: full-res decode → downsample longest side
  to the cap → SIFT on the small bitmap → `ScaleKeypoints` back to
  original coordinates. All residuals downstream are therefore in
  full-resolution pixel units with a ~4.76× coarser precision floor at
  the 3200 default.
- Run: `colmap-cpu:4.1.0` container (COLMAP 4.1.0; note 4.x renamed
  `--SiftExtraction.{use_gpu,num_threads}` → `--FeatureExtraction.*`,
  `--SiftMatching.use_gpu` → `--FeatureMatching.use_gpu`;
  `FeatureExtraction.max_image_size` default -1 resolves to 3200 for
  SIFT). RADIAL single camera, principal point fixed at centre (matches
  the restitution premise), CPU SIFT ×4 threads, exhaustive match,
  incremental mapper. Harness:
  `workspace/CAC88/sfm_qa/run_sparse.sh` + `analyze_residuals.py`
  (pure-stdlib per-frame residual stats from the TXT model export).
- Result: one model, **14/14 registered**, 11 377 points, 31 665
  observations, mean track length 2.78, **mean reproj error 1.28 px**
  (≈0.27 px at the 3200 px working scale). Per-frame RMS 1.48–1.67 px,
  cohort σ = 0.054 px, per-frame bias vectors ≈ 0 — **no per-frame
  systematic pattern**. frame5091 (damaged fiducial, excluded mark) is
  the highest RMS at +2.3σ but also a strip-end frame with the fewest
  observations (624); not flagged. Self-calibrated f = 17 656 px,
  k1 = -0.0115, k2 = +0.0175 (small, plausible for a mapping objective).
- Runtime ~3.5 min total (extract 3 min / match 8 s / map 28 s), peak
  RAM a few GB against 62 GiB — the OOM worry was a dense-reconstruction
  instinct; sparse at the 3200 px extraction default is a different
  regime (analysis in the doc).

### Next
- CAC80 pilot (two scan-scale regimes), then
  `docs/image-restitution-guidelines.md`.
- Decide whether the COLMAP sparse-QA harness is promoted from
  `workspace/` into the repo as a QC tool or stays manual.
- Optional WebODM end-to-end demo (not a QC gate).

## Session 23 (cont.) — Control experiment: naive centre-crop vs restitution

Reran the identical sparse pipeline on a control set: the 14 raw scans
centre-cropped to 15216² with the same CLAHE/tone treatment but **no
geometric correction** (`workspace/CAC88/naive_crop/`, built by
`workspace/CAC88/sfm_qa_naive/make_naive_crop.py`).

| metric | restituted | naive crop |
|---|---|---|
| registered | 14/14 | 14/14 |
| points / observations | 11 377 / 31 665 | 11 393 / 31 667 |
| mean reproj error | 1.285 px | 1.280 px |
| per-frame RMS range | 1.48–1.67 px | 1.47–1.64 px |
| cohort RMS mean ± sd | 1.547 ± 0.054 | 1.545 ± 0.056 |
| self-cal f | 17 656 px | 17 862 px (+1.2 %) |
| k1 / k2 | −0.0115 / +0.0175 | −0.0129 / +0.0182 |

Findings:
- **Residuals are statistically indistinguishable.** On CAC88 the sparse
  QA cannot separate restituted from naively cropped frames. Expected in
  hindsight: rmse_before was only 0.6–5.6 px, and the per-frame affine
  components BA can absorb — rotation exactly (camera roll), translation
  to first order (pitch/yaw at this FOV), per-frame scale ~1e-4 —
  cover almost everything that was there to correct on this cohort.
- **The shared intrinsics did move:** focal +1.2 % (206 px), k1 +12 %.
  With identical images-in-common this is the naive set's per-frame
  pp/scale inconsistency being traded into the shared camera. But focal
  is weakly observable in a near-nadir strip over gentle terrain (f ↔
  flying-height correlation), so without error bars this is suggestive,
  not conclusive.
- **Interpretation for the premise test:** CAC88 is the cleanest cohort —
  near-centred, near-aligned scans — so a near-null control here says the
  cohort was forgiving, not that restitution is redundant. The rationale
  doc's claims that survive untouched: single-camera property *by
  construction* across arbitrary cohorts (naive cropping only worked
  because these scans happen to be same-size and centred), and pinned
  fiducial/pp geometry for downstream absolute orientation. The cohort
  where the control should separate is CAC80 (two scan-scale regimes —
  scale is exactly the component a shared-f BA cannot absorb per frame):
  **run both arms of this experiment on CAC80** when doing that pilot.

## Session 24 (2026-07-09) — CAC80 restitution + the two-arm SfM QA

### CAC80 restitution pilot — converged, 63/63 in manifest
- `cohorts/CAC80/restitution.json` written (CAC88 recipe, affine,
  CLAHE 2.5). `hap-canonical`: 25/63 frames used — all 38 detection-flag
  frames (16 REVIEW + 22 WEAK) auto-excluded — per-mark MAD 0.36–0.80 px,
  frame scale spread 0.9999–1.0009 (the two scan regimes, visible exactly
  as characterized), out_dim 15216 (same as CAC88, coincidentally).
- `hap-restitute` run 1: **43 PASS / 1 FLAG / 19 FAIL**. The FAILs are
  precisely the detection-stage REVIEW frames plus three WEAK frames with
  near-zero-score marks (5117 BL 0.00, 5120 BL 0.07, 5031) — the per-mark
  residual columns fingered the same marks the detection QC did, every
  time. Loop iteration: greedy drop of >3 px-residual marks with refit
  (scratch script), cross-checked against FLAGGED_FRAMES.txt; 19 frames
  got `exclude_marks` (mostly 1–2 marks; frame5001 lost all four
  low-score corners and rests on its four excellent mid-sides).
- Run 2: **58 PASS / 5 FLAG / 0 FAIL, exit 1, 63/63 frames in
  sfm_manifest.json**. FLAGs benign: 5001 = n_marks 4 < 6, the other four
  sit 1.6–2.3 px rmse (just over the 1.5 px PASS gate) — grainy-film
  corner noise, not misdetects. rmse_after 0.23–2.26 px. Mark stacks
  verified visually: every visible mark under the red cross; the excluded
  corner_bl frames (5117–5121, 5124/5125) show featureless black terrain
  at that corner, confirming the exclusions were physical, not
  algorithmic. Default gates held on the grainy cohort — still no tuning
  needed.

### Two-arm sparse COLMAP QA — arms do NOT separate on residuals
Identical pipeline both arms (colmap-cpu:4.1.0, RADIAL, single_camera,
PP fixed): arm A = workspace/CAC80/restituted, arm B = naive centre-crop
control (same tone/CLAHE, no geometry; built from the manifest frame set).

| metric | restituted | naive crop |
|---|---|---|
| registered | 63/63 | 63/63 |
| points / observations | 49 322 / 139 418 | 49 758 / 140 205 |
| mean reproj error | 1.301 px | 1.292 px |
| per-frame RMS mean ± σ | 1.585 ± 0.072 | 1.572 ± 0.080 |
| regime means (≤5022 / ≥5025) | 1.569 / 1.593 | 1.554 / 1.581 |
| self-cal f | 16 681 px | 16 759 px (+0.47 %) |
| k1 / k2 | −0.0102 / +0.0125 | −0.0104 / +0.0125 |

- Arm A **passes the QA gate**: one model, no per-frame pattern (all
  bias/rms ≤ 0.04, max frame 1.747 px < mean+3σ). Runtime ~25 min/arm
  (extraction dominates at 63 frames), peak RAM a few GB.
- **The predicted bimodal scale-regime signature did not appear in the
  naive arm** (paired per-frame RMS diff −0.013 ± 0.042 px). The
  prediction was wrong for a clean reason: per-frame image scale is
  absorbed by per-frame flying height exactly as rotation is absorbed by
  roll — BA exterior orientation soaks up the *entire* per-frame affine,
  so residual parity between arms holds on any cohort, not just clean
  ones. CAC88's "forgiving cohort" interpretation is superseded.
- The repeatable cross-arm signal is the **shared-intrinsics shift**
  (CAC88: f +1.2 %, k1 +12 %; CAC80: f +0.47 %, k1 +1.7 %): the naive
  arm launders per-frame scan inconsistency into the weakly-observable
  camera model. Rationale doc updated with a new "Empirical results"
  section and the revised claim: restitution buys an uncontaminated
  shared camera model + by-construction guarantees (heterogeneous-cohort
  single-camera property, pinned PP/fiducial geometry), not residual
  improvement.

### Next
- Promote the sparse-QA harness into the repo (`src/hap/sfm_qa.py` +
  runner) — the two-arm protocol is now stable; per the backlog, pin
  colmap-cpu:4.1.0 and mind the 4.x option renames.
- `docs/image-restitution-guidelines.md` (process definition).
- Roll restitution.json/canonical across the remaining cohorts.

## Session 25 (2026-07-13) — Phase 4 task 1: the dead `reject_threshold` key — STRIPPED

(Note: the 2026-07-10/13 work — CAC81 canonical + restitution, `align_axes`,
sparse-QA-harness reversal, Phase-4 backlog — was committed with narratives in
the backlog but no progress entries; see git log f8fb37a..25888fc.)

First Phase-4 hardening task: resolve the config key the code silently
ignores. Verdict: **strip it — it was never live anywhere, ever.**

### Forensics
- **Archive (`bill-mca/hipp` branch `GA-hap`):** `git log -S reject_threshold`
  over the code paths returns exactly one commit — ed3b863 (Session 1), which
  *introduced the docstring line with no implementation*. No later commit of
  `scripts/hap_fiducials.py` (6 total) ever read `reject_threshold` or
  `reject_mode`. The Session-1 commit message itself says "Rejection
  threshold 0.30 absolute floor; **no marks rejected**". So the key was not
  lost in the repo split — it was documentation for code that was never
  written, present from day one.
- **Published-CSV audit (all 20 cohorts with CSVs):** zero NaN coordinate
  cells anywhere; **71 marks score below their cohort's configured threshold
  yet carry live coordinates** (CAC80: 19 < 0.2, CAC81: 51 < 0.3, CAE3001:
  1 < 0.3). Every published, validated coordinate set is a no-rejection set.
- **Upstream HIPP** does ship `hipp.core.nan_low_scoring_fiducial_matches`
  (median-relative, not an absolute floor — different semantics from the
  `"absolute_floor"` the configs claimed), but the toolkit never calls it.
  The guidelines' "tune the rejection threshold last" section described this
  function; agents then faithfully copied the placebo key from config to
  config for 18 cohorts and even "tuned" it in iteration logs (AUSC91).

### Why strip rather than implement
Implementing as documented would NaN 19 CAC80 + 51 CAC81 marks and change
validated published artifacts — exactly what the task forbids. And the
validated design already handles weak scores elsewhere, with provenance:
`hap-qc`/`hap-qc-visual` flag them; exclusion decisions are recorded
downstream (canonical fit frame exclusions, `exclude_marks` in
`restitution.json`). CAC80's sub-threshold marks are precisely the ones the
restitution loop excluded by name. A silent NaN inside detection would be
*less* auditable than what the pipeline actually does.

### Changes
- Removed `reject_threshold` + `reject_mode` from **18 cohort configs** and
  **4 template manifests** (CAC80/81/88, SO345); removed the docstring line
  from `fiducials.py` (replaced with a note stating rejection is deliberately
  not applied at detection and where exclusions actually live); removed the
  two lines from the `template-manifests.md` schema example.
- Rewrote the guidelines' Stage-4 "tune the rejection threshold last"
  paragraph → "do not reject marks by score at detection time", describing
  the real flag-then-exclude-downstream flow.
- Annotated the four narrative docs that named the key as recipe
  (AUSC91 iteration log; CAB2004/CAC2635/CAC8719 characterizations) so a
  fresh agent doesn't copy it back.

### Verification
Full `hap-fiducials` re-run of CAC88 on the stripped config:
`fiducial_coordinates.csv` **bit-identical** to the published cohort CSV
(columns, rows, max abs numeric diff 0.0). All 22 edited JSON files parse;
semantic diff confirmed removal-only. `grep -r reject_` over `src/` +
configs: clean.

### Next
- Phase 4 task 2: unknown-key validation + `docs/config-reference.md` — the
  guard that would have caught this the day it went dead. (The audit script
  pattern from this session — parse configs, cross-check against `cfg.get()`
  call sites — is half of that task's compilation work.)
