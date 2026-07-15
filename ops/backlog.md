# Backlog — Fiducial detection across the hap-frames test library

## Phase 1 image sets (complete)

| Session | Set | Frames | Path | Notes |
|---|---|---|---|---|
| 1 | SO345 | 15 | `~/hap-frames/SO/SO345/` | Existing templates + a sample frame (SO345_frame028) already in `workspace/input_data/` — use as the Stage 2 seed |
| 2 | CAC88 | 14 | `~/hap-frames/CAC/CAC88/` | Small set; pilot for the CAC camera |
| 3 | CAC80 | 63 | `~/hap-frames/CAC/CAC80/` | May seed templates from CAC88 results, but re-validate per guidelines |
| 4 | CAC81 | 84 | `~/hap-frames/CAC/CAC81/` | Largest set; same seeding caveat |
| 5 | — | — | — | Final report across the four Phase-1 sets |

## Phase 2 image sets (all remaining films — to do)

Measured 2026-07-03 from one sample frame per film (some via header read, not
full decode). This phase folds in **every hap-frames film Phase 1 does not
cover**: the first new families (AUSC, CAG, CAGC, MAP, SVY) plus a smaller CAC
member (CAC60), then extra CAC/CAG/MAP films and four further new families
(CAB, CAE, S, SOC) — **~20 films, ~100 frames, across ~14 work sessions with a
single report at the end.** All are full-resolution GA scans; per-frame
dimensions vary within a film (numbers below are representative, not exact).

**New wrinkles vs Phase 1:** the AUSC / CAGC / S / SOC families are **RGB**
(Phase 1 was all single-channel) — Stage 1 must decide a channel→grayscale
reduction before templating; a **16-bit RGB** family appears (SOC694 — also the
single largest frame in the whole library at ~2.4 GB); several families are
16-bit like SO345 rather than 8-bit like CAC; and MAP spans **16-bit
wide-aspect, 8-bit portrait, and half-res near-square** formats. Plan for the
size: process frames one at a time or in small batches, downsample for coarse
window/mark localization where the pipeline allows.

| Session | Set(s) | Frames | Path(s) | Format | Notes |
|---|---|---|---|---|---|
| 6 | AUSC91, AUSC142 | 5 + 5 | `~/hap-frames/AUSC/` | RGB 24-bit, ~20630×19335, ~1.2 GB | First colour sets; pick + record the channel→gray reduction |
| 7 | CAC60 | 5 | `~/hap-frames/CAC/CAC60/` | 8-bit L, 15104×14848, ~214 MB | Same CAC camera family as Phase 1 but smaller frame; seed from CAC88 templates + `blackhat` preprocess, re-validate |
| 8 | CAG67 | 5 | `~/hap-frames/CAG/CAG67/` | 16-bit, 20670×19753, ~779 MB | Single film; 16-bit like SO345 — try the SO seed as iter 0 |
| 9 | CAGC19, CAGC7505 | 5 + 5 | `~/hap-frames/CAGC/` | RGB, up to 20803×19732 | Largest frames on disk (CAGC7505 ~2.3 GB ea); plan memory carefully |
| 10 | MAP449, MAP450, MAP451, MAP454 | 1 + 2 + 1 + 1 | `~/hap-frames/MAP/` | 16-bit, ~19959×14573 | Distinct wide aspect (much shorter than tall dim of others) → likely different camera format; only 5 frames total across 4 films |
| 11 | SVY306, SVY447, SVY1358 | 5 + 5 + 5 | `~/hap-frames/SVY/` | Mixed | **SKIPPED (deferred)** — too hard for now; revisit later. SVY306/447 16-bit ~20150×19580; SVY1358 8-bit 15104² may be a different camera |
| 13 | CAC2635, CAC8719 | 5 + 5 | `~/hap-frames/CAC/` | 8-bit L; 16978×15785 & 16550×15747; ~256 / ~249 MB | Known CAC family (Phase 1). Seed from the CAC88/CAC80 templates + `blackhat` preprocess, re-centre windows per-film, re-validate |
| 14 | CAB2004 | 5 | `~/hap-frames/CAB/CAB2004/` | 8-bit L, 15883×14886, ~226 MB | **New family CAB.** Single-channel like CAC — try the CAC dark-`+` seed as iter 0, but characterize the mark layout from scratch |
| 15 | CAE3001 | 5 | `~/hap-frames/CAE/CAE3001/` | 8-bit L, 15954×15761 (~square), ~240 MB | **New family CAE.** Single-channel; characterize layout from scratch (CAC seed is the natural iter-0 guess) |
| 16 | CAG4054 | 5 | `~/hap-frames/CAG/CAG4054/` | 16-bit L, 20663×19740, ~779 MB | Same CAG family as Session 8 (CAG67). Reuse the CAG67 templates once Session 8 is done; else fall back to the SO345 16-bit seed |
| 17 | MAP1716, MAP3194 | 5 + 5 | `~/hap-frames/MAP/` | 8-bit L; MAP1716 12236×14616 (**portrait**), MAP3194 8999×9133 (~square, **half-res**); ~171 / ~79 MB | MAP family but **8-bit** (the Session-10 MAP was 16-bit wide-aspect). MAP1716 is taller-than-wide; MAP3194 is near-square at ~half the pixels — characterize each separately, don't assume one MAP template covers all |
| 18 | S113 | 5 | `~/hap-frames/S/S113/` | RGB 8-bit, 20832×19447, ~1.2 GB | **New family S.** First colour set outside AUSC — start from the Session-6 green-channel→gray reduction, re-validate the channel choice |
| 19 | SOC305, SOC694 | 5 + 5 | `~/hap-frames/SOC/` | RGB; SOC305 8-bit 20601×19302 (~1.2 GB), **SOC694 16-bit 21289×19870 (~2.4 GB)** | **New family SOC.** SOC694 is the **first 16-bit RGB set and the largest frame in the whole library** — process strictly one frame at a time. Different bit depths suggest 305 and 694 may be different cameras; check before sharing templates |
| 20 | — | — | — | — | **Single Phase-2 report** (same structure as Session 5), across every set above |

---

# Phase 1 — original CAC + SO sets (complete)

- [x] Session 1
- [x] Session 2
- [x] Session 3
- [x] Session 4
- [x] Session 5 --- final report

# Phase 2 — all remaining families: AUSC, CAC60, CAG, CAGC, MAP, SVY + CAC/CAG/MAP extras + new CAB, CAE, S, SOC (to do)

## Session 6 — AUSC (AUSC91 + AUSC142, 5 + 5 frames)

- [x] Full pipeline. **First RGB family** — Stage 1 must fix the channel→gray
      reduction before any templating. Both films likely share one AUSC camera;
      characterize AUSC91 first, then confirm AUSC142 reuses its templates.
      DONE: channel→gray = **green single-channel** (marks in neutral rebate).
      **The two films are DIFFERENT cameras**, not one: AUSC91 = 4 mid-side
      dot/tab/notch marks (per-position templates, converged iter 0, scores
      0.90–0.996); AUSC142 = 4 mid-side concentric-**ring** bullseyes (one
      shared template, converged; AUSC91 templates scored ~0.2 — did not
      transfer). Both: angle ≈ 90° (89.948° / 89.998°), opposing distances
      std ≤ 3.3 / 0.5 px, 0 flagged frames. No corner marks on either.

## Session 7 — CAC60 (5 frames)

- [x] Full pipeline, seeded from the Phase-1 CAC templates + `blackhat:25:2.5`
      preprocess (verified as iter 0), then re-validated. Note the smaller
      15104×14848 frame vs the ~16060² Phase-1 CAC films and whether that shifts
      the mark windows.
      DONE: same CAC 8-mark camera; frame is **14848×15104, wider than tall
      (W>H)** and ~7 % smaller/side → windows re-centred on CAC60 medians.
      Mid-sides converged iter 0 on the CAC80 template (dist std 0.34/0.39 px,
      angle 89.999°, scores 0.75–0.81). Corners are the faintest CAC corners yet
      (NCC ~0.2 with the real chip); solved with a **150 px synthetic idealized
      cross** template → scores 0.47–0.59, corner dist std 0.55/0.29 px, angle
      89.987°, corner↔mid-side PP agree ~2 px. 0 geometry flags, 1 weak-score.

## Session 8 — CAG67 (5 frames)

- [x] Full pipeline. 16-bit single film — try the SO345 corner-X seed as iter 0;
      characterize whether CAG shares SO's bright-X-on-corner layout or the CAC
      dark-`+` layout.
      DONE: **CAG shares SO's bright-X corners** — SO345 `corner_xcross`
      template converged at iter 0 (scores 0.90–0.95, diagonals 25055 px ≈
      SO345's 25050 → *same 16-bit camera*, W>H ~19753×20670). But CAG67 **adds 4
      mid-side fiducials SO345 lacks**: triangular tab/notch marks cut into the
      film rebate edge (top apex-up tab, bottom V-notch, left/right outward
      arrowheads), matched raw with per-position apex-centred templates (scores
      0.89–1.00). Corner angle 89.994°, mid-side 89.853° (systematic tab-shape
      asymmetry), corner↔mid PP agree ~14 px. 1 frame flagged (5257, benign
      ~0.1 % mid-side distance wobble, all marks correct).

## Session 9 — CAGC (CAGC19 + CAGC7505, 5 + 5 frames)

- [x] Full pipeline. RGB (reuse the Session 6 channel→gray finding as a starting
      point, re-validate). **Largest frames in the library** — CAGC7505 ~2.3 GB
      each; process strictly one frame at a time and downsample for coarse
      localization. Check whether CAGC19 and CAGC7505 are the same camera.
      DONE: green channel confirmed. **They are DIFFERENT cameras.** Both are
      8-mark (4 corner + 4 mid-side edge notches) W>H films. CAGC19 = **8-bit**,
      corners are **crosshair-in-circle reticles** (real chip, scores 0.80–1.0,
      diagonals ~24617 px, low green contrast). CAGC7505 = **16-bit** (largest
      frames in library, processed one at a time), corners are bright **×
      crosses** (synthetic idealized-× template per the CAC60 finding, scores
      0.78–0.81, diagonals ~25040 px). Corner geometry authoritative on both
      (angle 89.996–89.998°±≤0.002°, diagonal std ≤1 px). Mid-side triangular
      notches converge *across* the edge (opposing-dist std ~1–3 px) but their
      apex slides *along* the edge → mid-side angle wobbles 0.3–0.5° (registered
      a per-set mid-side angle tolerance in hap_qc_visual). 1 REVIEW frame each:
      CAGC19 frame5093 (MR slid into the rebate, genuine misdetect), CAGC7505
      frame835 (MB apex +17 px, benign wobble).

## Session 10 — MAP (MAP449 + MAP450 + MAP451 + MAP454, 5 frames total)

- [x] Full pipeline. Confirmed **distinct wide aspect (W:H ≈ 1.37)** = a
      different camera format. **Layout: 4 mid-side long `+` crosses only, NO
      corner marks** (corners are 45° chamfered). Each cross has a long arm ⟂ its
      edge (reaching the rebate) + short arm ∥ edge; template matching **slides**
      along the long arm, so detection uses a new **line-projection** method
      (`cross_projection`, `detect_cross_junction`) with a central-band rebate
      guard. The four **16-bit** frames (MAP449, MAP450×2, MAP454) CONVERGED in
      `config_MAP.json`: L–R 17627–17652 px (range 0.14 %), T–B 12650–12664 px,
      angle 89.96–89.99°, all reticles dead-on (1 REVIEW = benign +20 px
      cross-film scale on MAP454). **MAP451 PARKED as a blocker** (see
      `BLOCKERS.md`): 8-bit, single under-exposed frame, dark-cross-in-bright-box
      marks, mid-side-only → no cross-frame reproducibility possible with n=1;
      needs more MAP451 frames. Added a `dark_cross_projection` method (located
      3/4 MAP451 marks) for when they arrive / for Session 17's 8-bit MAPs.

## Session 11 — SVY (SVY306 + SVY447 + SVY1358, 5 + 5 + 5 frames) — REVISITED

- [x] **SVY1358 CONVERGED** (2026-07-05). Confirmed a **different camera** from
      SVY306/447: an **8-mark reseau-`+`** film (4 corner + 4 mid-side thin DARK
      `+` crosses printed into the image), 8-bit 15104². Detector
      `scripts/build_svy1358.py`: black-hat + **synthetic-`+` NCC** (junction
      matched filter — robust to the rebate edge that defeats line-projection),
      windows **anchored to the local content boundary + fixed inset** (corner
      ~395 px, mid ~195 px), **two-stage** (bottom/left/right anchored; top row
      mirror-predicted across the L–R axis, since the top rebate is thin/absent
      on this tilted scan). Result: mid-side square L–R 13855.1±5.2, T–B
      13857.4±3.1, **angle 89.997°±0.002°**; corner diagonals 19057/19038±~5 px
      (4/5 frames); **mid-vs-corner PP agreement 0.80 px mean, 1.02 px max**.
      Frame 5133 corners rejected (dark `+` on black forest canopy — physical
      dropout); its 4 mid-sides carry the PP. See
      `workspace/hap_eval_SVY1358/characterization.md`.
- [~] **SVY306 + SVY447 CHARACTERIZED, PARTIAL detection** (2026-07-05). Both
      are the **same camera**: 16-bit, ~20150×19580, **4-mark MID-SIDE-ONLY**,
      **dark rebate tabs** (stepped keystone spikes protruding inward, apex
      toward centre — CAB2004 tab family but INVERTED polarity), **no corner
      marks** (frame-number handwriting only). Detector `scripts/build_svy306.py`
      (boundary-protrusion apex, run-length rule): **T–B axis reliable** (SVY306
      19533±56, SVY447 18043±38; SVY447 pp_x≈10075≈frame-centre → a consistent
      PP axis), **L–R unstable on ~2/5 frames** (flat/stepped left/right tab
      inner edge slides + near-edge canopy spoofs the boundary). **Not converged
      — parked at PARTIAL.** Next: per-position **native tab-chip NCC** (CAB2004
      method), seeded from SVY447 frame5027. See
      `workspace/hap_eval_SVY306/characterization.md`. Do NOT reuse the SVY1358
      `+`-cross template.

## Session 13 — CAC extras (CAC2635 + CAC8719, 5 + 5 frames)

- [x] Full pipeline. **The `CAC` name is misleading — neither film is the
      Phase-1 CAC dark-`+` camera, and the two films are DIFFERENT cameras from
      each other.** Both are 8-mark (4 corner + 4 mid-side triangular tabs) W>H
      8-bit films. The CAC80/CAC88 dark-`+` seed does **not** apply.
      DONE: **CAC2635** = the **CAGC19 layout** — 4 **crosshair-in-circle
      reticle** corners (native reticle chip, scores 0.74–1.0) + 4 mid-side tabs
      (native apex chips, 0.86–1.0). Diagonals 20002 px (±4, 0.06 %), corner
      angle 89.991°, mid-side angle 89.996°. 0 flags, 5/5 OK.
      **CAC8719** = **different corners: bright X-crosses** (CAGC7505/SO345 style;
      native X chip, 0.49–1.0; `bl` weak 0.61 — frame-number annotation overlaps
      its arms, mark still dead-on) + 4 mid-side tabs (native apex chips,
      0.72–1.0). Diagonals 19996 px (±1.6, 0.02 %), corner angle 89.996°,
      mid-side angle 89.980°. 0 flags, 5/5 OK. Busy dark terrain (median 57)
      defeats boundary auto-location of tabs → apexes pinned visually then NCC'd
      with native chips. Both films: corners are the geometric authority; left
      mid-side sits amid the instrument-dial cluster on both.

## Session 14 — CAB2004 (5 frames)

- [x] Full pipeline. **New family CAB.** 8-bit single-channel like CAC, so the
      CAC dark-`+` template is the natural iter-0 seed — but characterize the
      mark layout (corners vs mid-sides, `+`/X/dot) from scratch and don't assume
      it matches CAC. Frame 15883×14886 (W>H).
      DONE: the CAC dark-`+` seed does **not** apply. CAB2004 is a **4-mark,
      MID-SIDE-ONLY** camera — all 4 corners are **rounded/chamfered with no
      fiducial** (verified at native res on all four). Layout = the **MAP
      pattern** (chamfered corners, mid-side-only) but with **bright wedge/finger
      tabs** (apex outward into the rebate, + adjacent V-notch), same tab family
      as the CAC8719/CAC2635 mid-sides. Detected by **native per-position tab
      chips + NCC** (raw, window 360); tips seeded by a **run-length protrusion
      finder** (`build_cab2004.py`). CONVERGED, 0 flags, 5/5 OK: opposing dist
      A(L–R) 14616.8 ±1.95, B(T–B) 14481.3 ±2.91 px (≤0.02 %); mid-side angle
      **88.381° ±0.005°** (the ~1.6° off-square is a reproducible reference
      asymmetry — thin left finger vs broader wedges — not a misdetect). Mid-side
      distance is the sole authority (no corners). `pp_x` spread is just seed
      frame5133's ~+130 px scan-framing translation. See
      `workspace/hap_eval_CAB2004/characterization.md`.

## Session 15 — CAE3001 (5 frames)

- [x] Full pipeline. **New family CAE.** 8-bit single-channel, near-square
      15954×15761. Characterize the layout from scratch; try the CAC seed as
      iter 0 and record whether it transfers.
      DONE: the CAC dark-`+` seed does **not** transfer. CAE3001 is a **4-mark,
      MID-SIDE-ONLY** camera — all 4 corners are **black/empty** (no fiducial,
      verified at native res). Each mid-side is a **DARK long-`+` cross whose
      junction sits on a bright over-exposed BOX** (long arm ⟂ edge, short arm ∥
      edge): the **MAP long-cross layout** (Session 10) but 8-bit and box-anchored.
      The central image `+` is the principal-point mark, not a fiducial. Detected
      by per-position box+cross chips + raw **NCC** (`build_cae.py`, window 300)
      — but NCC **slides along the long arm** (distA std 58 px). Fixed with a new
      `midside_refine: box_arm` step (keep the template's perpendicular coord,
      re-pick the along-arm coord as the darkest line — a *local* brightness
      minimum inside the box — near the expected position). A `dark_box_cross`
      projection method was tried first and rejected (arms are dark-*grey*, not in
      the frame's darkest pixels → projection locks onto terrain/rebate).
      CONVERGED, 0 weak, 4 OK, 1 benign REVIEW (5003, MT–MB +12 px = 0.08 %):
      opposing dist A(L–R) 14796.8 ±6.5, B(T–B) 14811.4 ±8.3 px (≤0.06 %);
      mid-side angle **89.87° ±0.15°** (the ~0.25° wobble is along-arm reference
      jitter, not a misdetect — registered a per-set angle tol like CAGC).
      Mid-side distance is the sole authority (no corners). See
      `workspace/hap_eval_CAE3001/characterization.md`.

## Session 16 — CAG4054 (5 frames)

- [x] Full pipeline. Same CAG family as Session 8 (CAG67), 16-bit. Reuse the
      CAG67 templates as iter 0 once Session 8 is complete; otherwise fall back
      to the SO345 corner-X 16-bit seed. Confirm CAG4054 shares CAG67's layout.
      DONE: **CAG4054 IS CAG67 — same camera, textbook template reuse.** Same
      dims/scale (20663×19740, W>H, 16-bit). Layout confirmed identical at native
      res: 4 bright-X corners + 4 mid-side edge tabs (top apex-up tab, bottom
      V-notch, L/R outward arrowheads). The CAG67 templates + fractions
      **converged at iter 0 with zero adaptation**: corner diagonals 25082 px
      (std ≤0.8, ≈ CAG67's 25055 → same camera), corner angle 89.999°±0.001°,
      mid-side dist 19438/19467 px (std ≤1.4), mid-side angle 89.884°±0.005° (the
      same systematic ~0.12° tab asymmetry CAG67 had, 89.853°), corner↔mid PP
      agree ~18 px, PP std ~1 px. Scores: corners 0.81–0.92, mid-sides 0.86–0.95.
      0 flags, 5/5 OK. Corner contrast varies (TL bright, TR faint) but NCC
      handles it. See `workspace/hap_eval_CAG4054/iteration_log.md`.

## Session 17 — MAP extras (MAP1716 + MAP3194, 5 + 5 frames)

- [x] Full pipeline. MAP family but **8-bit** (the Session-10 MAP was 16-bit
      wide-aspect). MAP1716 is 12236×14616 — **portrait** (taller than wide),
      unusual for the library; MAP3194 is 8999×9133, near-square at ~half the
      pixel count. Characterize each separately; do not assume the Session-10 MAP
      template (or one MAP template) covers these. Only 5 frames each, so lean on
      visual spot-checks.
      DONE: **both are the MAP family** — 4 mid-side long thin BLACK `+` crosses
      (long arm ⟂ edge reaching rebate, short arm ∥ edge) + a central `+` PP mark
      (not a fiducial), **NO corner marks** (chamfered/plain, verified). The
      Session-10 `cross_projection` (line-projection after `blackhat:25`) method
      applies to both; fractions had to be recentred per film (Session-10 values
      mis-centred).
      **MAP3194 CONVERGED** (`config_MAP3194.json`): recentred fractions + a tight
      per-label LEFT window (half 110) to reject a false bright column over the
      dark vegetated left side. Opposing distances **L–R 7596 ± 4.3 px** (0.13 %),
      **T–B 7611 ± 1.3 px**, angle **89.871° ± 0.014°** (~0.13° off-square,
      systematic like Session-10 MAP). Left mark score 0.30 (intrinsically faint
      over vegetation; geometry authoritative). 0 outlier frames, 5/5 marks
      on-junction in closeups.
      **MAP1716 PARKED as a blocker** (see `BLOCKERS.md`): 8-bit **portrait**,
      **under-exposed** (median 16–41), grainy, with a bottom **data strip** (so
      image mid-height ≈ 0.44 of the TIFF). Long arms detectable (top_x std
      16 px) but each opposing distance depends on the **short-arm junction
      coordinate**, which sits below the grain/under-exposure noise floor over
      terrain — **±40 px even by eye**. Three methods (cross_projection;
      offset-band dark-mask; directional line-SE blackhat) all leave
      opposing-distance spread ~100–400 px (best distA std 104, distB std 33) vs
      MAP3194's 1–4 px. Same root cause as the MAP451 blocker but at n=5, so it's
      intrinsic mark faintness, not sample size. Best-effort coords + closeups
      recorded (`workspace/build_map1716.py`).

## Session 18 — S113 (5 frames)

- [x] Full pipeline. **New family S.** RGB 8-bit, 20832×19447 (~1.2 GB) — first
      colour set outside AUSC. Start from the Session-6 green-channel→gray
      reduction and re-validate the channel choice before templating; then
      characterize the mark layout.
      DONE: **channel→gray = RED, not green** — re-validation shows the reticles
      are printed strongest in the red record (~2× green contrast on all 4
      corners; tabs similar). Green (Session-6 default) is wrong for S113.
      Layout = **8 marks: 4 corner crosshair-in-circle RETICLES + 4 mid-side
      triangular EDGE TABS** (the CAGC19/CAC2635 family, but a distinct camera —
      diagonal 24621 px). Constellation offset right of frame centre
      (PP ≈ (0.499, 0.534)); left tab sits amid the instrument-dial cluster.
      Shared reticle chip + 4 per-position tab chips (RED, raw NCC), windows
      corner 380 / mid-side 320. **CONVERGED at iter 0, 0 flags, 5/5 OK:**
      corner diagonals 24621/24622 px (std ≤1.5), corner angle 89.999°±0.001°,
      mid-side dist 18996/19017 px (std ≤1.0), mid-side angle 89.984°±0.002°,
      corner↔mid-side PP agree ~8 px, scores 0.94–1.00 corners / 0.87–1.00
      mid-sides. See `workspace/hap_eval_S113/characterization.md` +
      `iteration_log.md`.

## Session 19 — SOC (SOC305 + SOC694, 5 + 5 frames)

- [x] Full pipeline. **New family SOC.** RGB. **SOC694 is the first 16-bit RGB
      set and the largest frame in the whole library (~2.4 GB each,
      21289×19870)** — process strictly one frame at a time and downsample for
      coarse localization. SOC305 is 8-bit RGB (~1.2 GB, 20601×19302); the
      differing bit depth suggests 305 and 694 may be different cameras — check
      before sharing a template. Reuse the Session-6 channel→gray finding as a
      starting point, re-validate.

  **DONE (Session 19):** SOC305 and SOC694 are **DIFFERENT cameras** (the
  bit-depth tell held, cf. CAGC Session 9). Both **CONVERGED at iter 0, 0 flags,
  5/5 OK**; configs `workspace/config_SOC305.json` / `config_SOC694.json`,
  outputs in `workspace/hap_eval_SOC305/` and `workspace/hap_eval_SOC694/`
  (`characterization.md` + `iteration_log.md` in each).
  - **SOC305** (8-bit RGB, ~19302×20601): **4 mid-side concentric-ring BULLSEYE
    targets, NO corner marks** (AUSC142 layout family). Channel **GREEN** (rings
    high-contrast on black rebate; green sharp). Constellation shifted inboard on
    the left (left ring x-frac 0.088, instrument-dial + sprocket margin). Shared
    ring template, raw NCC. Scores 0.70–0.81 (unimodal). Opposing dist A (L–R)
    18296.7 ± 1.5 px, B (T–B) 18298.2 ± 1.9 px, angle 89.998° ± 0.001°, PP std
    ~7–8 px. Mid-side distance is the sole geometric authority.
  - **SOC694** (16-bit RGB, ~19891×21309, ~2.4 GB): **4 corner crosshair-in-circle
    RETICLES, NO mid-side fiducials** (film-edge notches are not marks; left
    margin = altimeter/clock dials + ASO logo). Channel **RED** (reticles
    strongest in red, p99 R/G/B 64/48/35, S113-consistent). Constellation shifted
    inboard on the left (left reticles x-frac ~0.117). Shared reticle template
    (synthetic-aligned centre), raw NCC. Scores 0.98–1.00 (**highest of any
    set**). Opposing diag A (TL–BR) 25125.3 ± 4.4 px, B (TR–BL) 25133.2 ± 3.4 px,
    angle 89.997° ± 0.002°, PP std ~5–6 px.
  - **Memory:** SOC694 processed strictly one 2.4 GB frame at a time, freed
    between frames; whole run peaked at **6.1 GB RSS**. Coarse mark-localization
    on a ×4 downsample.

## Session 20 — Phase 2 report (single report, all sets)

- [x] Write `docs/hap-frames-fiducial-report-phase2.md` (same structure as
      Session 5: per-set characteristics, iteration narrative, metrics tables +
      QC plots, problem frames, process assessment) across **every set in this
      phase** — AUSC, CAC60, CAG67, CAGC, MAP (Sessions 6–10), plus the
      CAC/CAG/MAP extras and the new CAB/CAE/S/SOC families (Sessions 13–19).
      Note the SVY skip (Session 11). Record all guideline amendments the new
      formats forced: RGB channel→gray reduction, 2.3–2.4 GB frame memory
      handling, 16-bit RGB, wide-aspect / portrait / half-res MAP layouts, and
      the CAB/CAE/S/SOC camera characterizations. Commit + push to Gitea.

## Phase 3 — Image restitution (spec'd, not started)

Spec: `docs/image-restitution-spec.md` (written 2026-07-09). Goal: close the
detection → SfM gap with two config-driven CLIs and a QC-backpressure loop.

**SfM validation strategy (revised 2026-07-09, progress Session 23):**
every cohort's SfM QA runs **two arms** through the same sparse-only
COLMAP pipeline — (A) restituted frames, (B) naive centre-crop control
(same out_dim/tone/CLAHE, no geometric correction). Reprojection
residuals gate arm A (convergence, no per-frame systematic pattern =
SfM-ready); the **cross-arm comparison** is what measures restitution's
value, and the sharper metric there is the self-calibrated intrinsics
shift, not the residuals. Lesson from CAC88: on a near-aligned cohort
the arms are residual-indistinguishable, because BA absorbs per-frame
rotation (roll), translation (≈pitch/yaw at this FOV) and tiny scale —
but the naive arm's intrinsics drifted (f +1.2 %, k1 +12 %). Residual
parity on a clean cohort is therefore expected, not a failure;
restitution's standing claims are the by-construction single-camera
property across heterogeneous cohorts and the pinned pp/fiducial
geometry. CAC80 (two scan-scale regimes — per-frame scale is what a
shared-focal BA cannot absorb) is the discriminating cohort.

- [x] Implement `hap-canonical` (`src/hap/canonical.py`): Procrustes-align
      detections, derive per-cohort `canonical_coordinates.json`.
      DONE (2026-07-09): generalized Procrustes with NaN-tolerant marks,
      reference scale pinned to the cohort median frame scale, per-mark
      median + MAD, PP-centred out_dim canvas. Run on **CAC88 first**
      (better-quality set than CAC80): 10/14 frames used (4 detection-flag
      exclusions), all mark MADs ≤ 0.28 px, frame scale spread 1e-4,
      out_dim 15216; canonical diagonals/angle reproduce the detection
      invariants. `cohorts/CAC88/{restitution,canonical_coordinates}.json`.
- [x] Implement `hap-restitute` (`src/hap/restitute.py`): affine to canonical
      output frame, warp + tone + optional CLAHE, `restitution_qc.csv`,
      mark-stack QC grids, `sfm_manifest.json`, PASS/FLAG/FAIL exit codes.
      DONE (2026-07-09): all spec Stage-B features, exit codes 0/1/2 verified.
- [x] Pilot on CAC88 (small set), then CAC80 (tests the two scan-scale
      regimes); tune default gates against reality.
      CAC88 DONE (2026-07-09): **14/14 PASS, exit 0**, one loop iteration —
      the known frame5091 damaged `midside_bottom` FAILed (28 px residual,
      correctly fingered by the per-mark residuals), excluded from the fit
      via `exclude_marks`, re-run → rmse_after 0.14–0.41 px, shear
      ≤0.0022°. Default gates held without tuning.
      CAC80 DONE (2026-07-09): canonical from 25/63 frames (38 detection
      flags excluded), per-mark MAD ≤0.80 px, scale spread 1e-3 = the two
      scan regimes, out_dim 15216. Restitute run 1: 43 PASS / 1 FLAG /
      19 FAIL — the FAILs are exactly the 16 detection REVIEW frames + 3
      near-zero-score WEAK frames. One loop iteration: greedy >3 px
      residual mark drops (each matches the mark detection QC fingered)
      → run 2 **58 PASS / 5 FLAG (benign) / 0 FAIL, 63/63 in manifest**,
      rmse_after 0.23–2.26 px. Default gates held on the grainy cohort
      too; mark stacks verified visually (excluded corner_bl frames show
      featureless black terrain at that corner).
- [x] **SfM validation of restituted CAC88** — the load-bearing premise
      test; do this before rolling restitution out to other cohorts.
      Sparse-only COLMAP in bilby's CPU-only COLMAP container: feature
      extraction with `--ImageReader.single_camera 1` (one shared
      OPENCV/RADIAL camera model), match, map, bundle-adjust. Success
      criterion per `docs/restitution-rationale.md`: convergence with no
      per-frame systematic pattern in reprojection residuals. Dense
      reconstruction is NOT needed for this QA (sparse BA is where the
      camera model and residuals live). Memory planning + `max_image_size`
      mechanics: `docs/colmap-sparse-qa-memory.md`.
      DONE (2026-07-09): **PASS.** COLMAP 4.1.0 (`colmap-cpu:4.1.0`),
      RADIAL single camera, one model, **14/14 frames registered**, 11.4k
      points / 31.7k obs, mean reproj error 1.28 px (full-res units;
      extraction at default 3200 px ⇒ ~0.27 px at working scale).
      Per-frame RMS 1.48–1.67 px, cohort sd 0.054 px — no outlier frame,
      no per-frame pattern (frame5091, the damaged-fiducial frame, is
      highest at +2.3σ but is also a strip-end frame with fewest obs).
      Self-calibrated f=17656 px, k1=-0.0115, k2=+0.0175. Total runtime
      ~3.5 min, peak RAM a few GB. Harness + residual analysis:
      `workspace/CAC88/sfm_qa/{run_sparse.sh,analyze_residuals.py}`
      (gitignored).
- [x] Control arm on CAC88 (naive centre-crop, no restitution) — origin
      of the two-arm strategy above. DONE (2026-07-09): 14/14 registered,
      residuals statistically identical to arm A (1.280 vs 1.285 px mean,
      per-frame RMS 1.47–1.64 vs 1.48–1.67 px); intrinsics shifted
      (f 17862 vs 17656 px, k1 −0.0129 vs −0.0115). Full table in
      progress Session 23. Harness:
      `workspace/CAC88/sfm_qa_naive/{make_naive_crop.py,run_sparse_naive.sh}`.
- [x] **CAC80 two-arm SfM QA — the discriminating experiment.** After
      the CAC80 restitution pilot: both arms, same pipeline, compare
      registration, per-frame RMS uniformity (the two scale regimes
      should surface as a bimodal per-frame pattern in the naive arm),
      and the cross-arm intrinsics shift. Expected outcome: arms
      separate; if they *don't*, that's a real finding against
      restitution's marginal value for SfM and belongs in
      `docs/restitution-rationale.md` either way.
      DONE (2026-07-09): **the arms did NOT separate on residuals** —
      arm A (restituted) 63/63 registered, mean 1.301 px, per-frame RMS
      1.48–1.75 px σ 0.072, no pattern (PASS); arm B (naive crop) 63/63,
      1.292 px, σ 0.080; **no bimodal regime pattern in the naive arm**
      (regime means 1.554 vs 1.581 px; paired diff −0.013 ± 0.042 px).
      Mechanism, now understood: per-frame scale is absorbed by per-frame
      flying height (f↔H correlation), like rotation→roll and
      translation→pitch/yaw — **BA exterior orientation absorbs the whole
      per-frame affine**, so residual parity holds on *any* cohort. What
      shifted again is the shared intrinsics (f 16 681→16 759 px +0.47 %,
      k1 −0.0102→−0.0104): the naive arm trades scan inconsistency into
      the weakly-observable camera model. Restitution's SfM claim revised
      in `docs/restitution-rationale.md` (new "Empirical results"
      section): uncontaminated shared intrinsics + by-construction
      guarantees, not residual improvement. Harness:
      `workspace/CAC80/sfm_qa{,_naive}/` (gitignored).
- [x] ~~Promote the sparse-QA harness from `workspace/` into the repo~~
      **Decision reversed (2026-07-10):** given the CAC80 finding (BA
      exterior orientation absorbs the whole per-frame affine, so the
      two arms never separate on residuals), the harness is NOT a
      per-cohort QC gate. Parked on side branch **`side/sfm-qa-harness`**
      (`sfm_qa/` + README) instead of promoting to `src/`. Revisit when
      we have an image set with a **known camera calibration** — ground
      truth against which to test the intrinsics-shift claim (the one
      metric that did separate the arms).
- [ ] Optional demo, not a QC gate: one-off WebODM ortho run (bilby's
      container) on a restituted cohort as an end-to-end plausibility
      check. Needs camera-parameter override / synthetic EXIF (film scans
      carry none) and GCPs for the ortho to be georeferenced; treat any
      failure as a downstream-integration finding, not restitution
      backpressure.
- [ ] Write `docs/image-restitution-guidelines.md` — the agent skill /
      process definition, mirroring `fiducial-detection-guidelines.md`.
- [ ] Add `restitution.json` + `canonical_coordinates.json` to each existing
      cohort as the loop is run across the library.
- [ ] **Per-camera output box sizing.** `hap-canonical` now squares the
      canonical layout to the pixel grid (`align_axes`, default on) and
      sizes `out_dim` from the de-rotated fiducial extent + `margin`.
      The right box, though, is a property of the *camera layout*, not a
      per-cohort guess: for CAC80 the exposed image runs ~200 px beyond
      the fiducial rectangle (fiducials sit inside the picture) with only
      ~15–34 px of rebate, so a fixed `margin` per cohort is a stopgap
      (CAC80 set to a provisional `margin: 64`). Define, per camera
      layout, the box that clips rebate without eating image — likely a
      layout-keyed default (corner-vs-midside extent, known rebate width)
      that cohorts inherit. Finalize each on regen + visual inspection.

### PR #1 review follow-ups (2026-07-15)

Findings from the code review of the restitution PR (merged as-is; none block
the CAC80/81/88 results). Two bugs first, then smaller hardening items.

- [ ] **Bug: `n_marks_pass` in a config `gates` block crashes
      `hap-restitute`.** The gate merge (`restitute.py`) does
      `{k: tuple(v) for k, v in cfg.get("gates", {}).items()}`, but
      `n_marks_pass` is a scalar → `tuple(6)` raises TypeError. The next
      line reads `gates.n_marks_pass` from config, so it is meant to be
      settable. Latent today (no committed config sets `gates`); fix by
      skipping non-pair keys in the merge. Add a regression test.
- [ ] **Bug: mark-stack red cross is misplaced for near-edge marks — now
      every corner mark.** The QC crop origin is clamped
      (`max(0, y - stack_r)`) but the cross is always drawn at
      `stack_r + frac - 1`. With `margin: 64` corner marks sit ~65–75 px
      from the canvas edge (`stack_r = 80`), so the clamp fires and the
      cross lands ~5–15 px off the canonical position. Also fix the
      smaller systematic error: `frac - 1` is only right when
      `frac >= 0.5` (since `y = round(cy)`); use `cy - round(cy)`.
      Matters because the mark stacks are the spec's *visual invariant*.
      After fixing, **re-verify the CAC80/81/88 mark stacks** — the
      recorded visual checks predate the margin-64 regen (f91af1b).
- [ ] **`rmse_before_px` / `rmse_after_px` use different mark sets**
      (`valid` vs `used`): for frames with `exclude_marks`, "before"
      includes the misdetected mark and "after" doesn't, so the
      before/after bar chart overstates what the fit bought. Either
      compute both over `used` (perhaps reporting a separate
      `rmse_before_all_px`) or document the asymmetry where the CSV is
      described.
- [ ] **`hap-canonical` can emit invalid JSON**: a mark missing from every
      used frame stays NaN through `nanmedian` and `json.dump` writes a
      literal `NaN` (non-standard JSON). Guard: error out naming the mark
      instead of writing a file downstream tools can't parse.
- [ ] **Floor `min_marks` by transform kind**: an affine fit with < 3
      points (or similarity with < 2) is degenerate — `lstsq` returns an
      exactly-fitting nonsense transform instead of failing. Enforce
      min 3 affine / 2 similarity regardless of the config value.
- [ ] **Cross-check `channel: null` RGB handling between detection and
      restitution.** `restitute.load_native` maps `channel: null` on a
      3-channel image to channel 0 (red); verify `fiducials.py` does the
      same for RGB cohorts (CAB2004, CAE3001, CAGC…) before any of them
      goes through Stage B, or restitution will warp different pixels
      than the ones detection measured.
- [ ] **Make CLAHE `tileGridSize` configurable** alongside `clip_limit`
      (currently hardcoded 8×8 → ~1900 px tiles on a 15216² frame). Keep
      8×8 as the default.
- [ ] **Start a pytest suite with the restitution geometry functions.**
      First tests in the repo; the pure functions are cheap to cover:
      `fit_similarity` / `fit_transform` round-trips on synthetic
      transforms (incl. reflection guard), `axis_align_angle` on a
      fabricated tilted layout, `decompose` shear/rotation/scale,
      `gate_level`, `to_cv_matrix` vs `cv2.warpAffine` on a known point.
      Protects the geometry code through the Phase-4 refactors; would
      have caught the `n_marks_pass` crash.

## Phase 4 — Toolkit hardening (to do)

Purpose: make the toolkit cheap for a *fresh* agent (or human) facing a new
camera, and hard to misuse quietly. The three rough edges this phase removes:
config that fails soft (keys silently ignored or defaulted), per-camera
knowledge living in toolkit source instead of cohort recipes, and a cold start
that currently requires reading ~10 iteration logs to know where to begin.
Partial cohorts (MAP451, MAP1716, SVY306/447) are explicitly OUT of scope —
they stay parked in `BLOCKERS.md` / their characterization notes.

**Phase doctrine — the method-escalation ladder.** Phase-1/2 history shows
simple beats clever: CAG4054 converged at **iter 0 on CAG67's recipe** with
zero adaptation; most other films converged on **plain native template chips +
windowed NCC**; every custom detector in `fiducials.py` (`cross_projection`,
`dark_cross_projection`, `dark_box_cross`, `box_arm` refine, boundary tracing,
synthetic chips) exists because ONE specific, documented failure mode defeated
NCC. The risk as the detector zoo grows is an agent reaching for exotic
methods first. So every new set must be attempted in this order, and each
rung's attempt + evidence logged in `iteration_log.md` even when it fails:

1. **Re-use an existing recipe** (iter 0): pick the nearest solved cohort by
   observable Stage-1 features, run its templates + config unchanged, then
   re-validate geometrically per the guidelines. Never skip this rung, even
   when the set "looks new".
2. **Mint simple native template chips**: one clean frame, one tight crop per
   mark position, plain windowed NCC + subpixel. Enter this rung only after
   rung 1 has demonstrably failed on *both* scores and geometry (recorded
   numbers, not impressions).
3. **Custom troubleshooting methods**: enter only with rung-2 evidence naming
   the specific failure mode (e.g. "NCC slides along the long arm: distA std
   58 px"), and pick the method matched to that failure mode via the triage
   index. A custom method adopted without a logged rung-1 and rung-2 attempt
   is a process violation, not a solve.

Tasks (ordered — earlier tasks are the enforcement machinery later ones rely
on; one task per iteration):

- [x] **Resolve the dead `reject_threshold` config key.** The `fiducials.py`
      docstring documents it ("score below which a mark is NaN'd, applied
      last") and 18 cohort configs carry it (some with `reject_mode`), but
      nothing in `src/` reads either key — presumably lost in the extraction
      from the pre-split repo. Determine whether the archived pipeline
      actually applied it (check the archive repo, and whether published
      `fiducial_coordinates.csv` files contain NaN'd low-score marks). Then
      either implement it (NaN marks below threshold after detection, before
      geometry QC) or strip it from the docstring and all configs. If
      implemented: re-run one carrier cohort (e.g. CAC80) and diff against the
      published CSV — the published recipes must keep meaning what they meant
      when validated. Purpose: a config key the code silently ignores is the
      exact failure class this phase exists to kill; resolve the live
      instance before building the guard.
      DONE (2026-07-13): **STRIPPED, not implemented — the key was never
      live anywhere, ever.** Archive forensics (`bill-mca/hipp` `GA-hap`,
      `git log -S`): the docstring line was written in the very first
      pipeline commit (ed3b863, Session 1, whose own message says "no marks
      rejected") and **no version of any repo ever read either key** — not
      lost in the split; never implemented. Published-CSV audit across all
      20 cohorts: **zero NaN'd marks anywhere**, and 71 sub-threshold marks
      carry live coordinates (CAC80 19 < 0.2, CAC81 51 < 0.3, CAE3001
      1 < 0.3) → every validated coordinate set is a no-rejection set, so
      implementing would have changed validated outputs. (Upstream HIPP's
      `nan_low_scoring_fiducial_matches` — median-relative, different
      semantics — is never called by the toolkit either.) Removed the keys
      from 18 configs + 4 template manifests + docstring +
      `template-manifests.md` schema; rewrote the guidelines'
      "tune the rejection threshold last" paragraph to the actual design
      (report all scores; QC flags weak marks; exclusions live downstream in
      canonical/`exclude_marks` where they're recorded); annotated the 4
      cohort narrative docs naming the key. Verified: full CAC88 re-run on
      the stripped config is **bit-identical** to the published CSV
      (max abs diff 0.0).

- [ ] **Unknown-key validation + config reference.** Every tool
      (`hap-fiducials`, `hap-qc`, `hap-qc-visual`, `hap-canonical`,
      `hap-restitute`) errors on unrecognised top-level config keys at load
      (shared helper; escape hatch for `_comment`-style keys). Write
      `docs/config-reference.md` enumerating every consumed key — type,
      default, which tool/detector reads it — compiled from the `cfg.get()` /
      `cfg[...]` call sites. Purpose: converts the worst soft failure (a
      typo'd key silently falling back to a default) into a loud one; this
      guard would have caught `reject_threshold` the day it went dead.

- [ ] **Machine convergence gate in `hap-qc`.** Encode the guidelines'
      "Convergence criteria" checklist as per-criterion machine checks —
      score unimodality / no systematically weak position, opposing-distance
      spread, intersection-angle spread, corner↔mid-side PP agreement, PP
      stability — each PASS/FLAG/FAIL with a printed verdict block and exit
      code 0/1/2, mirroring `hap-restitute`'s existing gate pattern.
      Tolerances come from the cohort config (next task) with guideline
      defaults. Purpose: a mistuned config currently produces plausible
      numbers a reader must interpret; a red FAIL + nonzero exit makes
      failure loud for Ralph loops and humans alike — and gives the
      escalation ladder its objective "this rung failed" evidence.

- [ ] **Move per-camera QC tolerances from source into cohort configs.**
      `qc_visual.py` hardcodes recipe knowledge keyed by set name:
      `SCORE_FLOOR`, `ANG_TOL_OVERRIDE` (CAGC/CAGC19/CAE3001 mid-side angle
      wobble), `DIST_TOL`/`ANG_TOL`. Every new camera has meant editing
      toolkit source ("registered a per-set angle tolerance in
      hap_qc_visual"), which violates the repo's own recipe-vs-toolkit split.
      Add a `qc` config block (`score_floor`, `dist_tol_px`, `angle_tol_deg`,
      per-group overrides), migrate the existing dict entries into the
      affected cohort configs, keep current values as defaults, and have both
      `hap-qc-visual` and the new convergence gate read it. Purpose: recipes
      stay complete and self-contained; toolkit source stays camera-agnostic.

- [ ] **Codify the escalation ladder in
      `docs/fiducial-detection-guidelines.md`.** Add a normative section
      (between Stages 1 and 2) stating the three rungs above, the
      evidence-before-escalation rule, and the logging requirement (failed
      rungs recorded in `iteration_log.md` with score + geometry numbers).
      Amend Stage 2 to read "seed from the nearest cohort recipe first;
      native chips are rung 2" and note that custom detectors must cite the
      rung-2 failure mode they answer. Cite the worked examples: CAG4054
      (rung-1 win), S113/CAB2004 (rung-2 wins), MAP long-cross / CAE3001
      box-arm (justified rung-3 escalations with logged evidence). Purpose:
      the guidelines are the process definition agents follow — the ladder
      has to live there, not in a session prompt.

- [ ] **Build the cohort triage index — `cohorts/INDEX.md` +
      `cohorts/index.json`.** One row per solved cohort: film, camera layout
      (4/8 marks, corner/mid-side), mark morphology (dark `+`, bright X,
      reticle-in-circle, ring, dot/tab, notch, boxed `+`), bit depth,
      channels + channel→gray reduction, preprocess, detection method,
      seed pointers (config, templates, iteration log). Then a routing
      section **organized by the ladder**: observable Stage-1 features →
      nearest rung-1 seed cohorts → rung-2 chip-minting notes for that mark
      family → historical rung-3 method per documented failure mode. The
      index must present custom detectors as escalations tied to failure
      evidence — never as a first-choice menu alongside plain NCC. The
      machine-readable `index.json` mirrors the table so an agent can query
      it without parsing prose. Purpose: turns the cold start from "read ~10
      iteration logs" into "read one table", while structurally enforcing
      recipe-reuse-first.

- [ ] **(Optional, last) `hap-triage` Stage-1 helper.** One command taking a
      config-less frame path (or two): prints per-frame dimensions, dtype,
      channel count, exposure stats (median/percentiles); saves the eight
      proportional window-region crops as PNGs for visual mark
      identification; if `cohorts/index.json` exists, prints candidate
      rung-1 seed cohorts by nearest observable features. Purpose: mechanizes
      the mechanical half of Stage 1 so the agent spends its judgment on mark
      morphology and seeding, not on writing throwaway inspection scripts.
      Explicitly a helper — it suggests, the agent characterizes.
