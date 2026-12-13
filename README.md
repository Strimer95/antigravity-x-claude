# Antigravity × Claude (`hq` Dual-Brain Bridge)

[![Python 3.8+](https://img.shields.io/badge/Python-3.8%2B-blue?logo=python&logoColor=white)](https://www.python.org/)
[![Dependencies](https://img.shields.io/badge/Dependencies-Zero-brightgreen)]()
[![Platform](https://img.shields.io/badge/OS-Windows%20%7C%20macOS%20%7C%20Linux-lightgrey)]()
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

**Type `hq` inside Google Antigravity (Gemini) to bring your real local Claude Code into the exact same chat — read-only, tamper-proof receipts, zero fake roleplay.**

---

## Why This Exists

When you ask a single AI for a "second opinion," it agrees with itself or roleplays another model from memory. When you copy-paste between two apps, you lose all workspace context.

**Antigravity × Claude** connects **Google Antigravity (Gemini)** directly to your local **Claude Code** so both frontier models inspect the same workspace and debate high-stakes decisions inside one conversation.

### What It Unlocks
* **Real Dual-Brain Debate (Zero Roleplay):** Gemini invokes your real local Claude binary and prints Claude's verbatim, unedited response alongside its own view.
* **Tamper-Proof Receipts:** Every call saves Claude's untouched raw JSON envelope + SHA-256 prompt hash on disk — verify any reply anytime with `python hq_call.py --verify latest`.
* **Single-Writer Safety:** Claude is strictly locked to `Read, Grep, Glob` (zero `Bash`, `Edit`, or `Write`) so two AIs can never corrupt your code or fire duplicate API calls.
* **Persistent Multi-Turn `hq` Mode:** Say `hq` once to enter Dual-Brain mode (Claude remembers follow-ups via `--resume`); say `end hq` anytime to return to Gemini-only mode.

---

## How It Works

```mermaid
flowchart LR
    U["You: 'hq should we ship this?'"] --> G["Google Antigravity (Gemini)"]
    G --> S["hq_call.py (Zero-Dep Bridge)"]
    S -->|"Read, Grep, Glob ONLY"| C["Local Claude Code CLI"]
    C -->|"Raw JSON + SHA-256 Receipt"| R["logs/receipts/*.json"]
    C -->|"Verbatim Reply"| G
    G --> O["Combined Reply: Receipt + Claude + Gemini"]
```

---

## Prerequisites

1. **Google Antigravity IDE** (Gemini).
2. **Claude Code inside Antigravity IDE** — install the **Claude Code extension** in Antigravity IDE and sign in with your Claude account (`hq_call.py` automatically finds the extension's bundled native binary on Windows, macOS, and Linux!).
   * *Alternatively*, standalone **Claude Code CLI** (`npm install -g @anthropic-ai/claude-code`) signed in on your machine also works automatically.
3. **Python 3.8+** (no `pip install` needed — 100% standard library).

---

## Quick Start

### Option 1: 1-Prompt AI Auto-Setup (Easiest)
Open Google Antigravity and paste this exact prompt — your AI will install and wire everything for you automatically:

```text
Clone https://github.com/Strimer95/antigravity-x-claude into ~/.antigravity-x-claude,
verify `python ~/.antigravity-x-claude/hq_call.py --status` works,
and add the Dual-Brain HQ rule from examples/GEMINI_RULE.md into my global ~/.gemini/GEMINI.md
using the exact path to hq_call.py on my machine.
```

### Option 2: Manual Setup (60 Seconds)
1. **Clone the repo:**
   ```bash
   git clone https://github.com/Strimer95/antigravity-x-claude.git ~/.antigravity-x-claude
   ```
2. **Smoke-test Claude detection:**
   ```bash
   python ~/.antigravity-x-claude/hq_call.py --fresh "Reply in one line: Dual-Brain HQ is live."
   ```
3. **Wire the global `hq` rule:** Copy [`examples/GEMINI_RULE.md`](examples/GEMINI_RULE.md) into your global `~/.gemini/GEMINI.md` (replace `<PATH_TO_HQ_CALL>` with your local path).

---

## Example Live Output

When you type `hq should we refactor auth before launch?` in Antigravity, you get:

```text
=== HQ RECEIPT (TAMPER-PROOF) ===
model: claude-sonnet-4-5
session_id: a1b2c3d4-e5f6-4789-abcd-ef0123456789
hq_session_status: ACTIVE (say 'end hq' to exit Claude)
access_mode: READ_ONLY (Read,Grep,Glob)
resumed_session: False
timestamp_local: 2026-12-13 10:00:00 UTC
duration_ms: 4820
prompt_hash: sha256:9f86d081884c7d65...
raw_receipt_file: ~/.antigravity-x-claude/logs/receipts/hq_20261213_100000_a1b2c3d4.json
=== CLAUDE VERBATIM RESPONSE ===
Don't refactor auth 48 hours before launch. Token refresh works and test coverage is green...

---
Gemini (Builder Perspective):
Agree on holding the full rewrite — let's only patch the null-cookie edge case in middleware.py...
```

---

## Commands & Flags

| Command | What It Does |
| :--- | :--- |
| `hq <your question>` | Starts/continues Dual-Brain mode with Claude + Gemini |
| `end hq` | Runs `python hq_call.py --end` and returns to Gemini-only mode |
| `--fresh` | Starts a brand-new Claude session (clears prior thread context) |
| `--model opus` | Escalates a tough question to Claude Opus (`default: sonnet`) |
| `--effort high` | Controls Claude reasoning effort (`low`, `medium`, `high`, `max`) |
| `--add-dir <path>` | Grants Claude read-only access to an extra folder |
| `--verify latest` | Cryptographically verifies the latest raw receipt wasn't altered |
| `--status` | Prints current active/inactive HQ session JSON |

---

## Troubleshooting

* **`Claude Code CLI not found`**: Make sure the **Claude Code extension** is installed in Antigravity IDE (or `claude` is on your PATH), or set `CLAUDE_BIN=/path/to/claude`.
* **Claude auth / rate-limit error**: Open the Claude Code panel in Antigravity IDE (or run `claude` in a terminal) once to confirm you are signed in and within your usage window.

---

## License & Author

Released under the [MIT License](LICENSE).  
Built by **Strimer95 (Ayush)**.
