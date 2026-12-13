---
name: antigravity-x-claude
description: >-
  Connect Google Antigravity (Gemini) to your local Claude Code CLI inside one
  chat with read-only single-writer safety (Read, Grep, Glob), multi-turn
  session memory (`hq` / `end hq`), and SHA-256 tamper-proof JSON receipts.
  Use when you want a genuine adversarial second opinion from Claude on code,
  architecture, debugging, or high-stakes decisions without roleplay or file
  conflicts.
license: MIT
metadata:
  author: Strimer95 (Ayush)
  version: "1.0.1"
  repository: https://github.com/Strimer95/antigravity-x-claude
---

# Antigravity × Claude (`hq` Dual-Brain Bridge)

Summon your real local **Claude Code** into an active **Google Antigravity (Gemini)** conversation — strictly read-only, with tamper-proof cryptographic receipts and zero fake roleplay.

## Prerequisites
1. **Python 3.8+** (zero external `pip` dependencies — pure standard library; Windows, macOS, and Linux).
2. **Claude Code** installed and signed in via **either**:
   - The **Claude Code extension** inside Antigravity IDE (native binary auto-detected), **or**
   - Standalone **Claude Code CLI** (`npm install -g @anthropic-ai/claude-code`).

## Installation
Clone or copy `hq_call.py` into `~/.antigravity-x-claude/`:

```bash
git clone https://github.com/Strimer95/antigravity-x-claude.git ~/.antigravity-x-claude
python ~/.antigravity-x-claude/hq_call.py --status
```

Then append the rule block from `examples/GEMINI_RULE.md` into your global `~/.gemini/GEMINI.md` (replacing `<PATH_TO_HQ_CALL>` with the local path to `hq_call.py`).

## Mandatory Operating Rules
When this skill is active:
1. **Invoke Real Claude on `hq`:** Whenever the user starts or includes `hq`, or while `~/.antigravity-x-claude/logs/hq_session_state.json` shows `"active": true`, run:
   ```bash
   python ~/.antigravity-x-claude/hq_call.py "<exact user request>"
   ```
   Use `--prompt-file <path>` for multi-line prompts, `--model opus` for deeper reviews, and `--fresh` to start a new session.
2. **Exit Cleanly on `end hq`:** Whenever the user says `end hq`, run:
   ```bash
   python ~/.antigravity-x-claude/hq_call.py --end
   ```
   Return to single-agent mode immediately.
3. **Zero Roleplay:** Never simulate, fabricate, or paraphrase a Claude response from memory. Always display the exact `=== HQ RECEIPT (TAMPER-PROOF) ===` block and Claude's verbatim response, followed by your own perspective.
4. **Failure Protocol:** If `hq_call.py` exits non-zero or times out, report the exact error directly — never substitute your own response as Claude's.
5. **Single-Writer Safety:** `hq_call.py` restricts Claude to `Read,Grep,Glob` only (zero `Bash`, `Edit`, or `Write`) so both agents never collide on files or external APIs.

## Receipt Verification
To cryptographically verify that the latest Claude reply matches the untouched JSON envelope saved on disk:

```bash
python ~/.antigravity-x-claude/hq_call.py --verify latest
```
