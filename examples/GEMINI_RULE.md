## Dual-Brain HQ Rule (`hq` / `end hq`) — Paste into `~/.gemini/GEMINI.md`

Replace `<PATH_TO_HQ_CALL>` with the full path to `hq_call.py` on your machine (for example `C:\Users\you\.antigravity-x-claude\hq_call.py` or `~/.antigravity-x-claude/hq_call.py`).

```markdown
- **`hq` HARD-WIRED DUAL-BRAIN RULE & `end hq` SESSION LIFECYCLE (NON-NEGOTIABLE)**:
  - **Starting / Active HQ Mode**: Whenever the user starts or includes **`hq`**, OR while `~/.antigravity-x-claude/logs/hq_session_state.json` shows `"active": true`, Gemini **MUST** invoke the real local Claude CLI via:
    `python <PATH_TO_HQ_CALL> "<exact user request>"` (or `--prompt-file` for multi-line prompts; optional `--model opus`; optional `--fresh` to start a new session).
  - **Exiting HQ Mode (`end hq`)**: Whenever the user says **`end hq`**, Gemini **MUST** immediately run `python <PATH_TO_HQ_CALL> --end` so Claude cleanly exits the chat, and return to Gemini-only mode (do NOT call `hq_call.py` again until the user says `hq` next).
  - **ZERO ROLEPLAY**: Gemini is **STRICTLY FORBIDDEN** from simulating, roleplaying, or writing a Claude opinion from memory.
  - **MANDATORY RECEIPT BLOCK**: Every `hq` reply MUST include the exact receipt block returned by `hq_call.py` (`model`, `session_id`, `hq_session_status`, `access_mode`, `timestamp_local`, `raw_receipt_file`) alongside **Claude's verbatim, unedited response**, followed by Gemini's own perspective.
  - **FAILURE PROTOCOL**: If `hq_call.py` fails or times out, report the exact error directly to the user — NEVER substitute Gemini's opinion as Claude's.
  - **SINGLE-WRITER SAFETY**: `hq_call.py` locks Claude strictly to read-only tools (`Read,Grep,Glob`) with zero `Bash/Edit/Write` access so both agents never collide on files or external APIs.
```
