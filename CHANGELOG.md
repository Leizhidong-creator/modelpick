# Changelog

All notable changes to ModelPick are documented here. The format follows Keep a Changelog; versions follow SemVer.

## [0.3.4] — 2026-12-03

### Fixed

- **The film would not play in a browser.** It was encoded without `+faststart`, so the `moov` index sat at the end of the file and the player had to download all 11.4 MB before showing a frame — which reads as an infinite spinner. Re-encoded with the index first, at CRF 23 and a lighter audio bitrate: 11.4 MB → 9.6 MB, and it now streams.
- **Two tests guard it from happening again**: one asserts `moov` precedes `mdat`, the other asserts the `docs/` copy has not drifted from `assets/`.

## [0.3.3] — 2026-12-03

### Changed

- **The film is re-shot a second time, and this time it is not slides.** The previous cut put one sentence on a black screen, one after another, with no captions — it read as a deck being narrated.
  - **Paper, not black.** Warm ground with grain and a soft vignette. Dark now appears once, for the command box, so contrast means something.
  - **Motion carries the argument.** Task cards fly in and price themselves; a spend bar grows and splits 86/14 with the waste hatched in rust; the cost formula builds line by line; a four-node pipeline draws and totals; constraints strike models out and the surviving count drops; every source row slides in with its read date.
  - **Bilingual subtitles are burned in.** English and 中文 on a translucent band, so the film works muted.
  - Still the same voice: Kokoro `am_michael` at 0.93. Still ~75 seconds.

### Fixed

- A node dot could invert its own geometry at small radii and crash the renderer mid-film.
- The survivor counter overlapped its own label, and the label was clipped at the right margin.

## [0.3.2] — 2026-12-03

### Fixed

- **The README showed the old banner.** GitHub's image proxy caches by URL, so a rewritten `social-preview.png` kept rendering the previous teal card. The card is now published as `social-card.png`, and the site's `og:image` points at the same file.
- **The loop animation jumped.** It revealed lines in seven coarse steps with an empty lower half. It now types the command, holds a short pause, fades each result line in on a fixed beat, holds, and resets — 43 frames at 20fps, 28 KB, one palette.
- **The button glyph rendered as a tofu box.** `↗` is not in Consolas; the label uses `→`.
- **The site still served the old film.** `docs/assets/` holds its own copy; the new 78-second cut and thumbnail are now synced there.
- Badge row reduced from five inconsistent colours to four in one colour.

## [0.3.1] — 2026-12-03

### Changed

- **The intro film is re-shot.** Same voice (Kokoro `am_michael`, 0.93), new script for the 0.3 catalog, and the gold "Instrument" palette instead of the old teal. 78 seconds. The old cut described features that no longer exist.
- **README rebuilt for scanning, not reading.** The banner is a clickable link to the site, followed by two buttons, a live terminal loop, and roughly a third of the previous word count.
- **README and site art regenerated.** Social card, CLI still, and the loop are all produced by `scripts/make_readme_assets.py` in the same palette as the film and the site, so the three no longer disagree.

### Added

- `scripts/make_film.py` — the film is reproducible: script, voice, palette, and frame layout are all in one file.

## [0.3.0] — 2026-12-03

### Added

- **Step 5** (StepFun, released 2026-12-01) and **GLM-5.4** (Z.ai, released 2026-11-23). Prices come from each provider's own row; both are tagged `estimated-quality` until a public benchmark exists. Catalog is now `2026.12.03`, 42 models.
- **`modelpick update` shows a diff.** Added, removed, and re-priced models are listed, in both human and `--json` output.
- **`docs/UPDATING.md`** — the runbook for adding a model and the rules for pricing and quality evidence.
- **The intro video is back on the site**, as a full-width poster directly under the hero, with a "New in 0.3" band.

### Changed

- **Unmeasured priors are discounted.** Models tagged `estimated-quality` lose `policy.confidence.estimatedQualityPenalty` points (default 6). Adding Step 5 at a hand-written prior had dropped the decision benchmark to 97%, because an untested model was winning cost-mode picks over tested ones. The benchmark is back at 100% because of this rule — stated here so it is not mistaken for independent validation.
- A data test forbids an `estimated-quality` model from carrying a high-confidence tag.
- `run_model` returns `costSource` (`provider` or `catalog`).

## [0.2.3] — 2026-12-03

### Fixed — money and keys

- **Video duration is a workload.** A 30-second request now prices 30 units instead of reusing the 5-second default, so the budget filter and the quote agree.
- **Rigging prices the rigged tier.** A rigged 3D asset is billed at the `rig + animation` variant instead of the plain textured default.
- **`run_model` bills cache and reasoning tokens.** Cached input uses the cached rate, reasoning tokens are counted, and a gateway-reported settled cost wins over the catalog price.
- **Google requests now send `maxOutputTokens`.** The reserved output budget was previously withheld from the provider.
- **OpenRouter uses its own model id** (`vendor/model`) instead of the direct-provider id.
- **An unroutable plan step returns `null`**, never `$0`. Plans carry `complete` and `unresolvedSteps`.
- **Negative and empty prices are rejected** by catalog validation (amount, cachedInput, variant lists).
- **MCP tool arguments are validated** before dispatch, so a negative `context_tokens` or `max_cost` can no longer produce a negative cost per solved task.

### Fixed — security

- **The key wizard no longer echoes the key in plaintext.** The readline interface is torn down around every hidden prompt.
- **Agent configs keep their permissions.** `setup` rewrites an existing MCP config with its original mode instead of forcing `0644`.
- **Windows key files get a real ACL.** `icacls` restricts `secrets.json` to the current user, and `secretsProtection()` reports what was actually applied.
- **Provider errors are redacted.** The request key and common key shapes are stripped before an error reaches the terminal or MCP.
- **A malformed request URL returns 400** instead of terminating the local key page.
- **`messages`-only routing works.** A call with no `prompt` routes from the last user turn.

### Changed

- `catalog/checksums.json` regenerated; `modelpick verify` is green again and reports `OK`.
- Policy description now states the real `qualityTolerance` instead of a stale number.
- README and the documentation site rebuilt around one honest framing: what is measured, what is a prior, and what is next.


## [0.1.0] — 2026-11-19

### Added

- Zero-dependency CLI (`pick`, `plan`, `compare`, `models`, `tasks`, `setup`, `mcp`, `keys`, `doctor`, `update`, `bench`).
- 41-model catalog across 18 providers: text, image, video, 3D, and audio.
- 20 task nodes with English/Chinese detection, capability filters, quality floors, and cost anchors.
- **Cost per solved task**: cache-aware price × expected attempts, with transparent retry model.
- MCP server with 7 tools: `pick_model`, `get_decision_packet`, `plan_workflow`, `compare_models`, `get_setup`, `list_models`, `explain_task`.
- Agent installers: Claude Code, Codex CLI, Cursor, DeepSeek Harness, Copilot CLI, generic MCP.
- Portable `SKILL.md`, Claude Code plugin, marketplace manifests, and `.agents` skill copy.
- Data-driven policy (`catalog/policy.json`) and private model overrides (`~/.modelpick/overrides.json`).
- 95 tests: unit, data integrity, integration, end-to-end, security, performance.
- 39-scenario development benchmark (115 runs) and 12-scenario held-out benchmark (35 runs).
- README, landing page, architecture/data/test docs, social preview, terminal renders, charts.
- CI matrix: Ubuntu/Windows/macOS × Node 20/22/24.

### Known limitations

- Not yet published to npm; install from GitHub.
- No live provider calls in the decision path.
- Media quality scores are priors, not independent measurements.
- Veo requires a Vertex project; Sora 2 is discontinued and intentionally absent.
- Windows MCP configs default to an absolute `node` path; portable configs use `cmd /c npx`.
