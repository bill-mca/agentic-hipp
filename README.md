# hap-geometry

Agentic toolkit for recovering interior geometry from Geoscience Australia
HAP historical aerial scans: fiducial-mark detection, geometric QC, and a
library of solved cameras.

**The pitch:** point an agent at a new image set; it uses these tools and the
prior solutions in `cohorts/` to characterize the camera — templates, detection
parameters, and calibrated fiducial coordinates — with QC evidence that the
result is trustworthy.

Extracted 2026-07-07 from the [bill-mca/hipp](https://github.com/bill-mca/hipp)
fork (branch `GA-hap`), where this work accreted around an unmodified copy of
upstream [HIPP](https://github.com/friedrichknuth/hipp). HIPP is now a pinned
git dependency. The old repo remains as the archive; its `progress.md`
chronicles the sessions that produced each cohort. Paths of the form
`workspace/hap_eval_<FILM>/` in iteration logs and characterization notes refer
to that pre-split layout (now `cohorts/<FILM>/` + `workspace/<FILM>/`).

## Layout

- `src/hap/` — the toolkit, installed as package `hap`:
  - `hap-fiducials <config.json>` (`hap/fiducials.py`) — config-driven
    full-resolution fiducial detection via HIPP's windowed NCC template
    matching; writes per-frame subpixel coordinates + match scores.
  - `hap-qc <config.json>` (`hap/qc.py`) — geometric QC: opposing distances,
    intersection angles, principal-point scatter, frame flagging.
  - `hap-qc-visual <config.json>` (`hap/qc_visual.py`) — visual QC: overlays,
    closeups, detection grids.
- `cohorts/` — **the deliverable**: one directory per solved camera holding
  the *recipe* (config, templates + manifest, calibrated coordinates,
  characterization notes, iteration log). Iteration logs double as worked
  examples for agents facing a new camera. One-off solver scripts
  (`build_svy*.py`) sit inside their cohort as provenance.
- `docs/` — `fiducial-detection-guidelines.md` (the process definition) plus
  phase reports and lessons.
- `ops/` — agent-loop automation: `ralph.sh`, `PROMPT.md`, `backlog.md`,
  `progress.md`.
- `workspace/` — gitignored wholesale. All QC/scratch output (overlays,
  closeups, grids) is cheap to regenerate from recipe + frames and never
  tracked.

## Setup

```bash
uv venv && uv pip install -e .
hap-fiducials cohorts/CAC80/config.json   # then hap-qc, hap-qc-visual
```

Frame TIFFs are expected under `~/hap-frames/` (immutable originals; cohort
configs reference absolute paths there). Note per-frame pixel dimensions vary
within a film — windows are computed proportionally per frame.

## Recipe vs. scratch

A *recipe* is everything an agent or human needs to process new frames from a
camera with zero re-solving. Recipes are small, mostly text, expensive to
produce (hours of agent iteration per camera) → tracked and published.
Everything else is cheap to regenerate → `workspace/`, one gitignore rule,
never tracked.

Cohorts without a `config.json` (`MAP1716`, `SVY306`, `SVY447`, `SVY1358`) are
partial solutions — see their characterization notes and `ops/progress.md`.
