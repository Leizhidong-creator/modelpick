<p align="center">
  <a href="https://leizhidong-creator.github.io/modelpick/">
    <img src="assets/social-preview.png" alt="ModelPick — the model router for AI agents" width="100%" />
  </a>
</p>

<h3 align="center">One model for everything is the expensive default.</h3>

<p align="center">
  <a href="https://leizhidong-creator.github.io/modelpick/">
    <img src="assets/btn-site.png" alt="Open the website" height="46" />
  </a>
  &nbsp;
  <a href="https://leizhidong-creator.github.io/modelpick/#video">
    <img src="assets/btn-film.png" alt="Watch the 90 second film" height="46" />
  </a>
</p>

<p align="center">
  <a href="https://github.com/Leizhidong-creator/modelpick/releases"><img alt="release" src="https://img.shields.io/github/v/release/Leizhidong-creator/modelpick?color=d6b26b&labelColor=08080a" /></a>
  <a href="LICENSE"><img alt="license" src="https://img.shields.io/badge/license-MIT-d6b26b?labelColor=08080a" /></a>
  <a href="package.json"><img alt="node" src="https://img.shields.io/badge/node-%3E%3D20.11-d6b26b?labelColor=08080a" /></a>
  <img alt="deps" src="https://img.shields.io/badge/runtime%20deps-0-8fbf9f?labelColor=08080a" />
  <img alt="tests" src="https://img.shields.io/badge/tests-233%20passing-8fbf9f?labelColor=08080a" />
</p>

<p align="center"><sub>42 models · 20 task nodes · 5 modalities · zero dependencies</sub></p>

---

<p align="center">
  <img src="assets/readme.gif" alt="ModelPick pricing one node as it runs" width="86%" />
</p>

## What it does

Your agent sends every step through one model. ModelPick picks a model **per node** and prices it **per solved task** — unit price × the attempts it actually takes.

- **Picks** — ranked for this exact task, after hard filters: text-in-image, rigging, a 30-second take, 1M context, open weights.
- **Prices** — cost per usable output, not $/M tokens. Retries included.
- **Runs** — executes text models with a key that never leaves your machine.
- **Admits what it doesn't know** — a score with no public benchmark is labelled a prior, and discounted so it cannot outrank a measured model.

```bash
npx -y github:Leizhidong-creator/modelpick pick "3D sword for a Unity game"
```

## Install

```bash
npm install -g modelpick                          # CLI + MCP server
modelpick keys --ui                               # local key page, 127.0.0.1 only
modelpick setup claude-code --global --write      # one-time MCP registration
modelpick run "fix this bug" --task coding-agent  # run, or let your agent call pick_model
```

Keys live in `~/.modelpick/secrets.json`, owner-only. Details: [docs/KEYS.md](docs/KEYS.md).

No key yet? Recommendations work fully offline. Local Ollama needs none at all.

→ **Full walkthrough: [start guide](https://leizhidong-creator.github.io/modelpick/start.html)**

## Works with

Claude Code · Codex CLI · Cursor · VS Code · GitHub Copilot CLI · DeepSeek Harness · any MCP client.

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

## Coverage

| | |
|---|---|
| **Text** | coding · review · refactor · debugging · planning · long-context · research · writing · translation · extraction · classification · data analysis · computer use |
| **Image** | generation · editing · text-in-image · 4K |
| **Video** | image-to-video · 30s takes · dialogue · native audio |
| **3D** | text-to-3D · image-to-3D · PBR · rigging |
| **Audio** | TTS · STT · music · timestamps |

## New in 0.3

**Step 5** (StepFun) and **GLM-5.4** (Z.ai), priced from the providers' own rows. `modelpick update` now prints what changed — added, removed, re-priced.

→ [How the catalog is kept current](docs/UPDATING.md)

## Honest about its limits

| | |
|---|---|
| Text quality | anchored to public leaderboards |
| Media quality | **expert prior, not a measurement** |
| Media execution | recommendation only — adapters are next |
| Decision benchmark | self-consistent by construction, not independent validation |

`modelpick verify` prints a receipt: hashes, invariants, benchmark results, catalog age.

## Develop

```bash
git clone https://github.com/Leizhidong-creator/modelpick && cd modelpick
npm test        # 233 tests, no install step, no dependencies
npm run validate
```

---

<p align="center">
  <a href="https://leizhidong-creator.github.io/modelpick/"><b>Website</b></a> ·
  <a href="https://leizhidong-creator.github.io/modelpick/start.html">Start guide</a> ·
  <a href="docs/ARCHITECTURE.md">Architecture</a> ·
  <a href="docs/DATA.md">Data</a> ·
  <a href="docs/UPDATING.md">Updating</a> ·
  <a href="https://github.com/Leizhidong-creator/modelpick/issues">Issues</a>
</p>

<p align="center"><sub>MIT © 2026 Lei Zhidong · catalog 2026.12.03</sub></p>
