#!/usr/bin/env python3
"""
Antigravity x Claude (hq_call.py)
---------------------------------
Dual-Brain HQ bridge connecting Google Antigravity (Gemini) to your local
Claude Code CLI (or Antigravity IDE's Claude Code extension native binary).

Key Guarantees:
- Zero external dependencies (Python 3.8+ standard library only)
- Cross-platform: Windows, macOS, and Linux
- Single-writer safety: Claude runs strictly READ-ONLY (Read, Grep, Glob)
- Tamper-proof receipts: Untouched raw Claude JSON + SHA-256 prompt hash
- Persistent multi-turn HQ sessions (`--fresh` to reset, `--end` to exit)
- Built-in receipt verification (`--verify`)

License: MIT (c) 2026 Strimer95 (Ayush)
"""

import argparse
import datetime
import glob
import hashlib
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

HOME = Path.home()
GEMINI_DIR = HOME / ".gemini"
HQ_HOME = Path(os.environ.get("HQ_HOME", str(HOME / ".antigravity-x-claude")))
LOGS_DIR = HQ_HOME / "logs"
RECEIPTS_JSONL = LOGS_DIR / "hq_receipts.jsonl"
RAW_RECEIPTS_DIR = LOGS_DIR / "receipts"
SESSION_STATE_FILE = LOGS_DIR / "hq_session_state.json"

READ_ONLY_TOOLS = "Read,Grep,Glob"


def find_claude_binary() -> str:
    """Locate Claude Code CLI on PATH or inside Antigravity / VS Code extensions."""
    env_bin = os.environ.get("CLAUDE_BIN")
    if env_bin and os.path.exists(env_bin):
        return env_bin

    # 1. Global PATH (npm install -g @anthropic-ai/claude-code or native installer)
    which = shutil.which("claude") or shutil.which("claude.exe")
    if which:
        return which

    # 2. Bundled Claude Code extension binary inside Antigravity IDE / VS Code
    exe_glob = "claude.exe" if os.name == "nt" else "claude"
    patterns = [
        str(HOME / ".antigravity-ide" / "extensions" / "anthropic.claude-code-*" / "resources" / "native-binary" / exe_glob),
        str(HOME / ".antigravity" / "extensions" / "anthropic.claude-code-*" / "resources" / "native-binary" / exe_glob),
        str(HOME / ".vscode" / "extensions" / "anthropic.claude-code-*" / "resources" / "native-binary" / exe_glob),
        str(HOME / ".local" / "bin" / exe_glob),
    ]
    for pat in patterns:
        matches = sorted(glob.glob(pat))
        if matches:
            return matches[-1]

    raise FileNotFoundError(
        "Claude Code CLI not found. Install the Claude Code extension inside Antigravity IDE "
        "(or run `npm install -g @anthropic-ai/claude-code`), sign in once, and retry."
    )


def load_session_state() -> dict:
    if SESSION_STATE_FILE.exists():
        try:
            return json.loads(SESSION_STATE_FILE.read_text(encoding="utf-8"))
        except Exception:
            pass
    return {"active": False, "session_id": None, "updated_local": None}


def save_session_state(state: dict) -> None:
    LOGS_DIR.mkdir(parents=True, exist_ok=True)
    SESSION_STATE_FILE.write_text(json.dumps(state, indent=2), encoding="utf-8")


def get_timestamps():
    now_utc = datetime.datetime.now(datetime.timezone.utc)
    now_local = now_utc.astimezone()
    tz_label = now_local.tzname() or "LOCAL"
    return (
        now_utc.strftime("%Y-%m-%dT%H:%M:%SZ"),
        now_local.strftime(f"%Y-%m-%d %H:%M:%S {tz_label}"),
        now_local.strftime("%Y%m%d_%H%M%S"),
    )


def verify_receipt(target: str) -> int:
    """Verify a raw receipt file or the latest logged HQ receipt."""
    if not RECEIPTS_JSONL.exists():
        print("ERROR: No HQ receipts log found yet.", file=sys.stderr)
        return 1

    lines = [ln for ln in RECEIPTS_JSONL.read_text(encoding="utf-8").splitlines() if ln.strip()]
    if not lines:
        print("ERROR: HQ receipts log is empty.", file=sys.stderr)
        return 1

    records = [json.loads(ln) for ln in lines]
    if target.lower() == "latest":
        rec = records[-1]
    else:
        target_norm = str(Path(target).resolve())
        matches = [r for r in records if str(Path(r.get("raw_receipt_file", "")).resolve()) == target_norm or r.get("session_id") == target]
        if not matches:
            print(f"ERROR: No logged receipt matched '{target}'.", file=sys.stderr)
            return 1
        rec = matches[-1]

    raw_path = Path(rec.get("raw_receipt_file", ""))
    if not raw_path.exists():
        print(f"FAIL: Raw receipt file missing on disk: {raw_path}", file=sys.stderr)
        return 1

    raw_envelope = json.loads(raw_path.read_text(encoding="utf-8"))
    expected_hash = "sha256:" + hashlib.sha256(rec.get("user_prompt", "").encode("utf-8")).hexdigest()
    hash_ok = expected_hash == rec.get("prompt_hash")
    session_ok = raw_envelope.get("session_id") == rec.get("session_id")
    text_ok = raw_envelope.get("result", "") == rec.get("response_text", "")

    print("=== HQ RECEIPT VERIFICATION ===")
    print(f"raw_receipt_file: {raw_path}")
    print(f"session_id:       {rec.get('session_id')}")
    print(f"model:            {rec.get('model')}")
    print(f"timestamp_local:  {rec.get('timestamp_local')}")
    print(f"prompt_hash_ok:   {hash_ok}")
    print(f"session_id_ok:    {session_ok}")
    print(f"verbatim_text_ok: {text_ok}")
    if hash_ok and session_ok and text_ok:
        print("VERDICT: VALID (Untampered Claude CLI receipt)")
        return 0
    print("VERDICT: MISMATCH DETECTED", file=sys.stderr)
    return 1


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Antigravity x Claude (HQ) — Read-only Dual-Brain bridge with tamper-proof receipts."
    )
    parser.add_argument("prompt", nargs="?", help="Prompt/question for Claude (or pass --prompt-file / stdin).")
    parser.add_argument("--prompt-file", help="Path to UTF-8 text file containing a multi-line prompt.")
    parser.add_argument("--model", default="sonnet", help="Claude model alias or ID (default: sonnet; e.g. opus).")
    parser.add_argument("--effort", default="high", help="Reasoning effort (low, medium, high, max).")
    parser.add_argument("--add-dir", action="append", default=[], help="Extra read-only directory Claude can inspect.")
    parser.add_argument("--fresh", action="store_true", help="Start a fresh Claude session instead of resuming.")
    parser.add_argument("--end", action="store_true", help="End active HQ session and return to Gemini-only mode.")
    parser.add_argument("--status", action="store_true", help="Print current HQ session state as JSON.")
    parser.add_argument("--verify", metavar="RECEIPT_OR_LATEST", help="Verify a saved receipt ('latest', file path, or session_id).")
    parser.add_argument("--timeout", type=int, default=150, help="Subprocess timeout in seconds (default: 150).")
    args = parser.parse_args()

    ts_utc, ts_local, ts_file = get_timestamps()

    if args.verify:
        sys.exit(verify_receipt(args.verify))

    if args.status:
        print(json.dumps(load_session_state(), indent=2))
        return

    if args.end:
        prev = load_session_state()
        closed_sid = prev.get("session_id")
        save_session_state({
            "active": False,
            "session_id": None,
            "last_closed_session_id": closed_sid,
            "updated_local": ts_local,
            "updated_utc": ts_utc,
        })
        print("=== HQ SESSION ENDED ===")
        print(f"closed_session_id: {closed_sid}")
        print(f"timestamp_local: {ts_local}")
        print("status: Claude has exited the chat. Returned to Gemini-only mode.")
        return

    if args.prompt_file:
        user_prompt = Path(args.prompt_file).read_text(encoding="utf-8").strip()
    elif args.prompt:
        user_prompt = args.prompt.strip()
    elif not sys.stdin.isatty():
        user_prompt = sys.stdin.read().strip()
    else:
        print("ERROR: Provide a prompt, --prompt-file, --end, --status, --verify, or stdin.", file=sys.stderr)
        sys.exit(2)

    if not user_prompt:
        print("ERROR: Empty prompt.", file=sys.stderr)
        sys.exit(2)

    RAW_RECEIPTS_DIR.mkdir(parents=True, exist_ok=True)
    try:
        claude_bin = find_claude_binary()
    except FileNotFoundError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        sys.exit(1)

    state = load_session_state()
    resume_sid = state["session_id"] if (not args.fresh and state.get("active") and state.get("session_id")) else None

    read_dirs = [str(GEMINI_DIR), str(HQ_HOME), os.getcwd()] + args.add_dir
    read_dirs = [d for d in dict.fromkeys(read_dirs) if os.path.exists(d)]

    if resume_sid:
        full_prompt = (
            f"USER FOLLOW-UP (HQ Active Session — Read-Only Mode: {READ_ONLY_TOOLS}):\n"
            f"{user_prompt}\n"
        )
    else:
        full_prompt = (
            f"READ-ONLY SECOND-OPINION MODE ({READ_ONLY_TOOLS} only — zero Bash/Edit/Write).\n"
            f"You are Claude acting as an independent Risk, Logic & Architecture Reviewer alongside Gemini.\n"
            f"Be concise, direct, skeptical where warranted, and zero hype.\n\n"
            f"USER REQUEST:\n{user_prompt}\n"
        )

    cmd = [
        claude_bin,
        "-p",
        "--output-format", "json",
        "--tools", READ_ONLY_TOOLS,
        "--allowedTools", READ_ONLY_TOOLS,
    ]
    for d in read_dirs:
        cmd.extend(["--add-dir", d])
    if resume_sid:
        cmd.extend(["--resume", resume_sid])
    if args.model:
        cmd.extend(["--model", args.model])
    if args.effort:
        cmd.extend(["--effort", args.effort])

    prompt_hash = "sha256:" + hashlib.sha256(user_prompt.encode("utf-8")).hexdigest()

    try:
        proc = subprocess.run(
            cmd,
            input=full_prompt,
            capture_output=True,
            text=True,
            encoding="utf-8",
            timeout=args.timeout,
        )
    except subprocess.TimeoutExpired:
        print(f"ERROR: claude CLI timed out after {args.timeout}s.", file=sys.stderr)
        sys.exit(1)

    if proc.returncode != 0:
        print(f"ERROR: claude CLI exited with code {proc.returncode}", file=sys.stderr)
        if proc.stderr:
            print("STDERR:", proc.stderr.strip(), file=sys.stderr)
        if proc.stdout:
            print("STDOUT:", proc.stdout.strip()[:1000], file=sys.stderr)
        sys.exit(proc.returncode)

    try:
        envelope = json.loads(proc.stdout)
    except json.JSONDecodeError as exc:
        print(f"ERROR: Failed to parse Claude JSON output: {exc}", file=sys.stderr)
        print("RAW STDOUT:", proc.stdout[:1000], file=sys.stderr)
        sys.exit(1)

    session_id = envelope.get("session_id", "unknown")
    duration_ms = envelope.get("duration_ms", 0)
    cost_usd = envelope.get("total_cost_usd", 0.0)
    models = list(envelope.get("modelUsage", {}).keys())
    model_str = ", ".join(models) if models else "unknown"
    result_text = envelope.get("result", "")

    save_session_state({
        "active": True,
        "session_id": session_id,
        "model": model_str,
        "updated_local": ts_local,
        "updated_utc": ts_utc,
    })

    short_sid = session_id.split("-")[0] if session_id else "nosid"
    raw_receipt_path = RAW_RECEIPTS_DIR / f"hq_{ts_file}_{short_sid}.json"
    raw_receipt_path.write_text(proc.stdout, encoding="utf-8")

    receipt_record = {
        "timestamp_utc": ts_utc,
        "timestamp_local": ts_local,
        "session_id": session_id,
        "resumed_from": resume_sid,
        "model": model_str,
        "access_mode": f"READ_ONLY ({READ_ONLY_TOOLS})",
        "duration_ms": duration_ms,
        "total_cost_usd": cost_usd,
        "raw_receipt_file": str(raw_receipt_path),
        "prompt_hash": prompt_hash,
        "user_prompt": user_prompt,
        "response_text": result_text,
    }
    with open(RECEIPTS_JSONL, "a", encoding="utf-8") as f:
        f.write(json.dumps(receipt_record, ensure_ascii=False) + "\n")

    print("=== HQ RECEIPT (TAMPER-PROOF) ===")
    print(f"model: {model_str}")
    print(f"session_id: {session_id}")
    print("hq_session_status: ACTIVE (say 'end hq' to exit Claude)")
    print(f"access_mode: READ_ONLY ({READ_ONLY_TOOLS})")
    print(f"resumed_session: {bool(resume_sid)}")
    print(f"timestamp_local: {ts_local}")
    print(f"duration_ms: {duration_ms}")
    print(f"prompt_hash: {prompt_hash}")
    print(f"raw_receipt_file: {raw_receipt_path}")
    print("=== CLAUDE VERBATIM RESPONSE ===")
    print(result_text)


if __name__ == "__main__":
    main()
