<p align="center">
  <img src="assets/social-preview.png" alt="ModelPick — pick the right model at every step" width="100%" />
</p>

<h1 align="center">ModelPick</h1>

<p align="center"><strong>The model router for AI agents — priced per solved task.</strong><br/>
Coding, image, video, 3D and audio. One CLI, one MCP server, every agent.</p>

<p align="center">
  <a href="https://github.com/Leizhidong-creator/modelpick/releases"><img alt="release" src="https://img.shields.io/github/v/release/Leizhidong-creator/modelpick?color=d6b26b&labelColor=08080a" /></a>
  <a href="LICENSE"><img alt="license" src="https://img.shields.io/badge/license-MIT-d6b26b?labelColor=08080a" /></a>
  <a href="package.json"><img alt="node" src="https://img.shields.io/badge/node-%3E%3D20.11-d6b26b?labelColor=08080a" /></a>
  <a href="https://modelcontextprotocol.io"><img alt="MCP" src="https://img.shields.io/badge/MCP-stdio-d6b26b?labelColor=08080a" /></a>
  <img alt="tests" src="https://img.shields.io/badge/tests-230%20passing-8fbf9f?labelColor=08080a" />
  <img alt="dependencies" src="https://img.shields.io/badge/runtime%20deps-0-8fbf9f?labelColor=08080a" />
</p>

<p align="center"><a href="https://leizhidong-creator.github.io/modelpick/">Website</a> · <a href="https://leizhidong-creator.github.io/modelpick/start.html">Start guide</a> · <a href="docs/VALUE.md">How value is defined</a> · <a href="docs/ARCHITECTURE.md">Architecture</a></p>

---

> **New in 0.3** — catalog `2026.12.03`: **Step 5** (StepFun) and **GLM-5.4** (Z.ai), priced from the providers' own rows. `modelpick update` now prints what changed — added, removed, re-priced — instead of only a version number. Models without a measured score are tagged and discounted, so a hand-written prior cannot outrank a tested model. [How the catalog is kept current →](docs/UPDATING.md)

---

## The expensive default

An agent that can write code, call tools and ship a feature usually routes every step through one frontier model. Classifying a support ticket costs the same as designing an architecture. Generating a barrel prop costs the same as writing the launch copy.

The bill shows up somewhere else: most of the spend goes to work that never needed a frontier model, and the hard nodes still fail because the model was chosen for the wrong modality.

| | One model for everything | ModelPick |
|---|---|---|
| Which model | whatever the agent defaults to | ranked for this exact node, after hard filters |
| What it costs | price per token | **price × expected attempts** |
| Wrong modality | discovered after the render | rejected before scoring |
| Your key | held by a gateway | a local file the tool never sends anywhere |

ModelPick is a **router, a cost calculator and a local-key executor** — not a gateway. Before each node it answers four questions:

1. **Which model?** Ranked for this task, after hard capability filters (context, text-in-image, rigging, clip length, open weights).
2. **What will it really cost?** Cost per solved task — list price × expected attempts, not $/M tokens.
3. **How do I connect it?** The env var, key URL, docs and API model id.
4. **How do I run it?** `run_model` executes text models with the key that stays on this machine.

```bash
npx -y github:Leizhidong-creator/modelpick pick "create a stylized 3D sword for a Unity game"
```

<p align="center">
  <img src="assets/terminal-pick.png" alt="ModelPick CLI recommending Tripo H3.1 for a 3D game asset" width="92%" />
</p>

---

## Scope, stated plainly

Half of every README is a promise. This section is the other half.

| Capability | Status |
|---|---|
| Rank models across 5 modalities, 20 task nodes | **Works today**, offline, no key required |
| Price every node per solved task with retries | **Works today** |
| Hard capability filters + budget + latency floors | **Works today** |
| Execute **text** models (OpenAI, Anthropic, Gemini, DeepSeek, OpenRouter, Ollama) | **Works today** |
| Execute **image / video / 3D / audio** | Recommendation only — adapters are next |
| Text quality scores | Anchored to public leaderboards |
| Image / video / 3D / audio quality scores | **Expert prior, not a measured benchmark** |
| Decision benchmark (dev + held-out) | Self-consistent by construction — see [Evidence](#evidence-and-its-limits) |

The media quality numbers are the honest weak point: they are priors, and they feed the attempt curve, which feeds the cost. Treat media costs as planning estimates, not invoices. A measured public leaderboard is the next milestone.

---

## Start here

| Step | Command | What happens |
|---|---|---|
| **1. Install** | `npm install -g modelpick` | CLI + MCP server. Node 20+, zero runtime dependencies. |
| **2. Add a key** | `modelpick keys --ui` | Local page. Pick a provider, paste, **Save & test**. Stored in `~/.modelpick/secrets.json`, owner-only. See [docs/KEYS.md](docs/KEYS.md). |
| **3. Connect an agent** | `modelpick setup claude-code --global --write` | One-time MCP registration. Restart the app. |
| **4. Run or ask** | `modelpick run "fix this bug" --task coding-agent` | Or let the connected agent call `pick_model`. |

No key yet? Recommendations work fully offline, and local Ollama needs no key at all: `modelpick run "hello" --local`.

**Windows, no prompts:**

```bat
npm install -g modelpick
modelpick keys --ui
```

If global install is blocked by policy, four fallbacks exist: `npx --yes --package=modelpick@latest`, the GitHub tarball, the static registry mirror, or the offline release tarball. See [install.html](https://leizhidong-creator.github.io/modelpick/install.html).

---

## Works with the agents you already use

`modelpick setup` writes the config for your agent. It backs up the existing file, keeps sibling MCP servers, preserves the file's permissions, and refuses to overwrite invalid JSON.

| Agent | Command | MCP file it uses |
|---|---|---|
| **Claude Code** | `setup claude-code --global --write` | `~/.claude.json` |
| **OpenAI Codex CLI** | `setup codex --global --write` | `~/.codex/config.toml` |
| **Cursor** | `setup cursor --global --write` | `~/.cursor/mcp.json` |
| **DeepSeek Harness** | `setup dsh --global --write --profile desktop` | `~/.dsh/profiles/<profile>/cordis.patch.yml` |
| **GitHub Copilot CLI** | `setup copilot` | `.mcp.json` |
| **VS Code / Copilot agent mode** | `setup vscode` | `.vscode/mcp.json` (`servers`) |
| **Any MCP client** | `modelpick mcp` | your client's stdio config |

```bash
# Claude Code
modelpick setup claude-code --global --write
# then restart, run /mcp, approve the server, and ask:
#   pick a model for a 3D sword for Unity
```

Plugin alternative, inside Claude Code:

```text
/plugin marketplace add Leizhidong-creator/modelpick
/plugin install modelpick@modelpick
```

Any MCP client:

```json
{
  "mcpServers": {
    "modelpick": {
      "command": "npx",
      "args": ["-y", "github:Leizhidong-creator/modelpick", "mcp"]
    }
  }
}
```

Tools exposed: `pick_model`, `run_model`, `get_decision_packet`, `plan_workflow`, `compare_models`, `get_setup`, `list_models`, `explain_task`. Recommendations need no key; only `run_model` does, and the key is never an MCP argument.

---

## The number that matters

Token prices are the wrong denominator. A model that is 10× cheaper per token but needs 1.8× the attempts and 2× the output is not 10× cheaper.

```
cost per solved task  =  unit price  ×  expected attempts
expected attempts     =  1 / (1 − 1.15 × (100 − quality) / 100)     capped at 4
```

That curve is a **model, not a measurement**, and the UI always shows it next to the number. It is the thing to argue with — swap it in `catalog/policy.json` and rerun the benchmark.

---

## What it covers

Twenty task nodes across five modalities. Each node has its own quality weights, quality floor and cost anchor.

| Modality | Nodes |
|---|---|
| **Text** | coding-agent · code-review · refactor · debugging · planning · long-context · research · writing · translation · extraction · classification · data-analysis · computer-use |
| **Image** | image-gen · image-edit |
| **Video** | video-gen |
| **3D** | 3d-gen |
| **Audio** | tts · stt · music |

```bash
modelpick models --modality 3d
modelpick tasks
```

---

## Evidence and its limits

`modelpick verify` prints a receipt: package hashes, catalog invariants, test coverage, benchmark results and checksums. Run it on any install and compare the hashes.

```bash
modelpick verify --json
```

The decision benchmark runs 115 development cases and 35 held-out cases across presets, budget constraints and ±20% price perturbations.

| Metric | Dev | Held-out | Target |
|---|---:|---:|---:|
| Top-1 acceptable | 100% | 100% | ≥75% |
| Top-3 acceptable | 100% | 100% | ≥92% |
| Hard constraints honoured | 100% | 100% | 100% |
| Price stability under ±20% | 100% | 100% | ≥80% |
| p95 decision latency | 1.1 ms | 1.1 ms | ≤300 ms |

**Read that honestly.** The accept lists and the scorer share a codebase, so a perfect score proves the engine is *self-consistent*, not that it is *right in the world*. It catches regressions; it cannot validate the quality priors. Treat it as a unit test for the router, not a claim about model quality.

Methodology and known gaps: [tests/TEST_PLAN.md](tests/TEST_PLAN.md), [bench/METHODOLOGY.md](bench/METHODOLOGY.md).

---

## Built to change

Prices move weekly and providers appear monthly. The engine, the retry curve and the presets are JSON.

```json
// ~/.modelpick/overrides.json
{
  "models": [{
    "slug": "my-private-model",
    "pricing": { "unit": "mtok", "input": 1, "output": 2 },
    "quality": { "overall": 88 }
  }],
  "policy": { "presets": { "cost": { "cost": 0.65 } } }
}
```

```
catalog/models.json   prices · API ids · quality · sources
catalog/tasks.json    20 nodes · weights · floors
catalog/policy.json   retry curve · presets · anchors
catalog/plans.json    multi-step workflows
```

```bash
npm run validate      # schema + invariants + source evidence
node bench/run.js     # decision benchmark
npm test              # 230 tests
```

---

## Commands

```bash
modelpick pick "generate a 3D game asset"          # rank models for one node
modelpick plan "launch video for my coffee brand"  # a model per step
modelpick compare claude-fable-5.2 gemini-4-carbon --task coding-agent
modelpick models --modality image --provider fal
modelpick show tripo-h3-1                          # endpoint, auth, curl, evidence
modelpick run "fix this bug" --task coding-agent    # execute with a local key
modelpick run "hello" --local                       # Ollama, no key
modelpick update --check                            # what changed, without writing
modelpick update                                    # fetch, validate, cache the newer snapshot
modelpick doctor                                    # install, keys, freshness
modelpick verify                                    # receipt with hashes
```

Common flags: `--task`, `--optimize {balanced|value|quality|cost|speed|privacy}`, `--max-cost`, `--min-quality`, `--open-weights`, `--available`, `--context`, `--exclude`, `--top`, `--json`.

---

## Honesty, limits, and what is next

- **Media quality is a prior.** Stated in the catalog, the UI and this file.
- **Catalog prices are dated.** `modelpick verify` reports catalog age; anything past 120 days is flagged stale.
- **Execution is text-only.** Image, video, 3D and audio adapters are the next milestone.
- **The benchmark is internal.** A public, measured leaderboard with real outputs and real invoices is the next milestone.
- **No telemetry, no proxy, no account.** Your key is a local file.

## Development

```bash
git clone https://github.com/Leizhidong-creator/modelpick
cd modelpick
npm test              # 230 tests, no install step, no dependencies
npm run validate
node bench/run.js
```

Contributions: corrections to a price or model id are the most valuable, and the easiest to merge. See [CONTRIBUTING.md](CONTRIBUTING.md).

---

<p align="center"><sub>MIT © 2026 Lei Zhidong · catalog 2026.12.03 · 42 models · 20 nodes · 5 modalities</sub></p>
