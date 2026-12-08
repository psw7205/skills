#!/usr/bin/env python3
"""Count skill invocations in Claude Code transcripts and list skills never invoked.

Reads ~/.claude/projects/*/*.jsonl plus <session-id>/subagents/*.jsonl. A model
invocation is a `Skill` tool_use; a user invocation is a typed `/name`. Other
agents (Codex, Antigravity) read SKILL.md without a recorded call and are not
counted. Stdlib only.
"""
import argparse
import glob
import json
import os
import re
import sys
import time
from collections import defaultdict

COMMAND_RE = re.compile(r"<command-name>/([^<\s]+)</command-name>")


def claude_home():
    return os.environ.get("CLAUDE_HOME") or os.path.expanduser("~/.claude")


def known_skills(dirs):
    names = set()
    for d in dirs:
        for path in glob.glob(os.path.join(os.path.expanduser(d), "*", "SKILL.md")):
            names.add(os.path.basename(os.path.dirname(path)))
    return names


def transcripts(since_days):
    root = os.path.join(claude_home(), "projects")
    files = glob.glob(os.path.join(root, "*", "*.jsonl"))
    files += glob.glob(os.path.join(root, "*", "*", "subagents", "*.jsonl"))
    if since_days:
        cutoff = time.time() - since_days * 86400
        files = [f for f in files if os.path.getmtime(f) >= cutoff]
    return files


def user_text(msg):
    content = (msg or {}).get("content")
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        # a tool_result that quotes a transcript is not a typed command
        if any(isinstance(b, dict) and b.get("type") == "tool_result" for b in content):
            return ""
        return "".join(b.get("text", "") for b in content if isinstance(b, dict) and b.get("type") == "text")
    return ""


def scan(files):
    usage = defaultdict(lambda: {"model": 0, "user": 0, "last": ""})
    seen = set()  # resumed sessions copy earlier records into a new file

    def hit(name, kind, rec, key):
        if key in seen:
            return
        seen.add(key)
        row = usage[name]
        row[kind] += 1
        row["last"] = max(row["last"], (rec.get("timestamp") or "")[:10])

    for path in files:
        with open(path, errors="ignore") as fh:
            for line in fh:
                if '"Skill"' not in line and "<command-name>" not in line:
                    continue
                try:
                    rec = json.loads(line)
                except ValueError:
                    continue
                msg = rec.get("message") or {}
                if rec.get("type") == "assistant":
                    content = msg.get("content")
                    for b in content if isinstance(content, list) else []:
                        if isinstance(b, dict) and b.get("type") == "tool_use" and b.get("name") == "Skill":
                            name = (b.get("input") or {}).get("skill")
                            if name:
                                hit(name, "model", rec, b.get("id"))
                elif rec.get("type") == "user":
                    for name in COMMAND_RE.findall(user_text(msg)):
                        hit(name, "user", rec, (rec.get("uuid"), name))
    return usage


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--skills-dir", action="append",
                    help="directory of <name>/SKILL.md to report on (repeatable; default ~/.claude/skills)")
    ap.add_argument("--since", type=float, default=90, help="transcripts modified in the last N days (0 = all)")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()

    known = known_skills(args.skills_dir or ["~/.claude/skills"])
    if not known:
        sys.exit(f"no SKILL.md found under {args.skills_dir or ['~/.claude/skills']}")
    files = transcripts(args.since)
    usage = scan(files)
    # plugin skills are recorded as "plugin:name"
    rows = [{"skill": n, **usage[n]} for n in usage if n.split(":")[-1] in known]
    rows.sort(key=lambda r: (-(r["model"] + r["user"]), r["skill"]))
    used = {r["skill"].split(":")[-1] for r in rows}
    never = sorted(known - used)
    if args.json:
        print(json.dumps({"since_days": args.since, "transcripts": len(files), "used": rows, "never": never},
                         ensure_ascii=False, indent=1))
        return
    print(f"skill-usage: {len(files)} transcripts, last {args.since:g} days, {len(known)} skills")
    print(f"  {'skill':34s}{'model':>6}{'user':>6}  last")
    for r in rows:
        print(f"  {r['skill'][:33]:34s}{r['model']:>6}{r['user']:>6}  {r['last']}")
    print(f"never invoked ({len(never)}): " + (", ".join(never) or "-"))


if __name__ == "__main__":
    main()
