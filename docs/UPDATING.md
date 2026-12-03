# Keeping the catalog current

A router is only as good as the date on its prices. This is the maintainer runbook for adding a model, changing a price, and shipping a catalog — and the rules that stop an unmeasured number from passing as a measured one.

## For users: pull the latest catalog

```bash
modelpick update --check   # what changed, without writing anything
modelpick update           # fetch, validate, and cache the newer snapshot
```

`update` now prints a diff, not just a version number:

```
  Catalog update
  installed 2026.11.19  available 2026.12.03 (42 models)
  + Step 5 · StepFun
  + GLM-5.4 · Z.ai
  ~ Claude Fable 5.2  input 8 / output 40 → input 7 / output 35
```

A snapshot that fails validation is never written. The bundled catalog inside the package is never modified; the update lands in `~/.modelpick/catalog-cache.json`.

## For maintainers: add a model

1. **Price from a first-party row.** Use the provider's own row on [models.dev](https://models.dev/api.json) or the provider's pricing page — not a reseller. Record both as `sources[]` with a `readAt` date.
2. **Quality: measured or labelled.**
   - If a public benchmark exists, use it and say which in `notes`.
   - If not, tag the model `estimated-quality`, and set the prior **at or below the closest measured peer**. Never above.
   - An `estimated-quality` model may not carry `frontier` or `benchmarked` — a test enforces this.
3. **Bump the snapshot.** Set `catalogVersion` and `updatedAt` to today.
4. **Run the gate:**

```bash
node scripts/checksums.js   # re-hash the catalog
npm run validate            # schema, invariants, evidence
node bench/run.js           # decision benchmark
node bench/holdout.js       # held-out benchmark
npm test                    # full suite
node bin/modelpick.js verify
```

## The estimated-quality discount

Models tagged `estimated-quality` are scored with `policy.confidence.estimatedQualityPenalty` points subtracted (default **6**). The reason is concrete, not theoretical:

When Step 5 was first added at a prior of 78, the benchmark dropped from 100% to 97% — in cost mode, a model nobody had measured was beating measured models on the strength of a number written by hand. That is the exact failure the cost engine exists to prevent.

Two things changed in response: the prior was lowered to sit below its closest measured peer, and the discount was added so the same mistake cannot recur for the next model. The benchmark returned to 100% **because** of that rule. That is stated here so nobody mistakes it for an independent validation.

When a measured score is published, remove the `estimated-quality` tag and replace the prior. The discount then stops applying automatically.

## What is deliberately not automated

Prices are not pulled live at decision time. A snapshot is reproducible, diffable, and auditable; a live price is none of those. Freshness is handled by dating every source and flagging any catalog older than 120 days as stale.
