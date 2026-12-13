# Antigravity × Claude (`hq` Dual-Brain Bridge)

[![Python 3.8+](https://img.shields.io/badge/Python-3.8%2B-blue?logo=python&logoColor=white)](https://www.python.org/)
[![Dependencies](https://img.shields.io/badge/Dependencies-Zero-brightgreen)]()
[![Platform](https://img.shields.io/badge/OS-Windows%20%7C%20macOS%20%7C%20Linux-lightgrey)]()
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

**Type `hq` inside Google Antigravity (Gemini) to bring your real local Claude Code into the same chat. Read-only, verified receipts, zero fake roleplay.**

---

## Why I Built This

When you ask a single AI for a second opinion, it usually agrees with itself or pretends to act like another model. When you copy-paste into another app, you lose all your workspace context.

**Antigravity × Claude** connects **Google Antigravity (Gemini)** directly to your local **Claude Code** so both models can read the same files and give independent answers inside one conversation.

### What It Does
* **Real Dual-Brain Answers:** Gemini calls your actual local Claude CLI and shows Claude's unedited response next to its own.
* **Verified Receipts:** Every call saves Claude's untouched raw JSON output and a SHA-256 prompt hash on disk. Run `python hq_call.py --verify latest` anytime to check nothing was faked.
* **Safe Read-Only Mode:** Claude only gets `Read`, `Grep`, and `Glob` (no `Bash`, `Edit`, or `Write`), so two AIs never overwrite each other's files or trigger duplicate actions.
* **Easy Session Control:** Type `hq` once to start (Claude remembers follow-ups via `--resume`). Type `end hq` anytime to go back to Gemini only.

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

## What You Need

1. **Google Antigravity IDE** (Gemini).
2. **Claude Code inside Antigravity IDE:** Install the **Claude Code extension** in Antigravity IDE and sign in with your Claude account (`hq_call.py` finds the extension's native binary automatically on Windows, macOS, and Linux).
   * Standalone **Claude Code CLI** (`npm install -g @anthropic-ai/claude-code`) also works out of the box.
3. **Python 3.8+** (standard library only, no `pip install` needed).

---

## Quick Start

### Option 1: Let Your AI Set It Up (1 Prompt)
Open Google Antigravity and paste this prompt. Your AI will install and wire everything for you:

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
2. **Test Claude detection:**
   ```bash
   python ~/.antigravity-x-claude/hq_call.py --fresh "Reply in one line: Dual-Brain HQ is live."
   ```
3. **Add the `hq` rule:** Copy [`examples/GEMINI_RULE.md`](examples/GEMINI_RULE.md) into `~/.gemini/GEMINI.md` and replace `<PATH_TO_HQ_CALL>` with your local path.

---

## Example Output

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
Gemini:
Agree on holding the full rewrite. Let's only patch the null-cookie edge case in middleware.py...
```

---

## Commands & Flags

| Command | What It Does |
| :--- | :--- |
| `hq <your question>` | Starts or continues Dual-Brain mode with Claude + Gemini |
| `end hq` | Runs `python hq_call.py --end` and switches back to Gemini only |
| `--fresh` | Starts a new Claude session (clears prior thread context) |
| `--model opus` | Switches to Claude Opus for tougher reviews (`default: sonnet`) |
| `--effort high` | Sets Claude reasoning effort (`low`, `medium`, `high`, `max`) |
| `--add-dir <path>` | Lets Claude read an extra folder |
| `--verify latest` | Verifies the latest raw receipt matches what was printed |
| `--status` | Prints current active/inactive HQ session JSON |

---

## Troubleshooting

* **`Claude Code CLI not found`**: Make sure the **Claude Code extension** is installed in Antigravity IDE (or `claude` is on your PATH), or set `CLAUDE_BIN=/path/to/claude`.
* **Claude sign-in or limit error**: Open the Claude Code panel in Antigravity IDE (or run `claude` in a terminal) once to confirm you are signed in.

---

## License & Author

Released under the [MIT License](LICENSE).  
Built by **Strimer95 (Ayush)**.
