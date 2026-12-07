#!/usr/bin/env python3
"""Install this skill's Herdr app overlay mods and keys into the Herdr home.

check (default): report drift, exit 1 if any. apply: copy mods, remove legacy
cloned layouts/mods when present (switching back to `main`), set this skill's
keys in keys.json (after a backup), then `herdr-app check` every mod. Stdlib only.
"""
import argparse
import filecmp
import json
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

SRC = Path(__file__).resolve().parent.parent / "mods"
HOME = Path(os.environ.get("HERDR_APP_HOME") or Path.home() / ".config/herdr-app")
# All mods run as layout-independent overlays (`mod.open`) so Herdr's shipped
# `main` layout stays active and receives upstream updates automatically.
KEYS = {
    "global": {
        "cmd-w": "mod.open:close-guard",
        "cmd-shift-k": "mod.open:quick-prompts",
        "cmd-alt-left": "mod.open:pane-edge-left",
        "cmd-alt-right": "mod.open:pane-edge-right",
    }
}
LEGACY_MODS = ("pane-edge",)
LEGACY_LAYOUTS = ("main-prompts", "main-pane-edge")
LEGACY_KEY_SECTIONS = ("layout:main-prompts", "layout:main-pane-edge")


def mod_drift():
    out = []
    for mod in sorted(p for p in SRC.iterdir() if p.is_dir()):
        for f in sorted(p for p in mod.iterdir() if p.is_file()):
            dest = HOME / "mods" / mod.name / f.name
            if not dest.exists():
                out.append((f, dest, "missing"))
            elif not filecmp.cmp(f, dest, shallow=False):
                out.append((f, dest, "differs"))
    return out


def key_drift(keys):
    return [(section, key, action) for section, binds in KEYS.items()
            for key, action in binds.items() if keys.get(section, {}).get(key) != action]


def herdr(*args):
    return subprocess.run(["herdr-app", *args], capture_output=True, text=True)


def active_layout():
    r = herdr("status")
    if r.returncode != 0:
        return None
    try:
        return json.loads(r.stdout).get("layout")
    except json.JSONDecodeError:
        return None


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("mode", nargs="?", choices=["check", "apply"], default="check")
    args = ap.parse_args()

    drift = mod_drift()
    for _src, dest, why in drift:
        print(f"mod   {why:8} {dest}")
    legacy_mods = [HOME / "mods" / name for name in LEGACY_MODS if (HOME / "mods" / name).exists()]
    for path in legacy_mods:
        print(f"mod   legacy   {path}")
    legacy_layouts = [HOME / "layouts" / f"{name}.json" for name in LEGACY_LAYOUTS
                      if (HOME / "layouts" / f"{name}.json").exists()]
    for path in legacy_layouts:
        print(f"layout legacy  {path}")

    kp = HOME / "keys.json"
    if not kp.exists():
        # A partial keys.json would replace Herdr's defaults, so only edit the one Herdr wrote.
        raise SystemExit(f"{kp} missing: open Herdr once so it writes its keys")
    keys = json.loads(kp.read_text())
    kdrift = key_drift(keys)
    for section, key, action in kdrift:
        print(f"key   {section} {key} -> {action} (now {keys.get(section, {}).get(key)})")
    legacy_sections = [s for s in LEGACY_KEY_SECTIONS if s in keys]
    for section in legacy_sections:
        print(f"key   legacy section {section}")

    clean = not drift and not legacy_mods and not legacy_layouts and not kdrift and not legacy_sections
    if args.mode == "check":
        print("in sync" if clean else "drift; run with apply")
        sys.exit(0 if clean else 1)

    for src, dest, _ in drift:
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(src, dest)
    if legacy_layouts:
        if active_layout() in LEGACY_LAYOUTS:
            r = herdr("do", "layout.switch", json.dumps({"name": "main"}))
            if r.returncode != 0:
                raise SystemExit(f"layout.switch to main failed: {(r.stdout + r.stderr).strip()}")
        for path in legacy_layouts:
            path.unlink()
    for path in legacy_mods:
        shutil.rmtree(path)
    if kdrift or legacy_sections:
        shutil.copyfile(kp, kp.with_name(f"keys.json.bak-{time.strftime('%Y%m%d-%H%M%S')}"))
        for section, key, action in kdrift:
            keys.setdefault(section, {})[key] = action
        for section in legacy_sections:
            keys.pop(section, None)
        kp.write_text(json.dumps(keys, indent=2) + "\n")

    failed = False
    for mod in sorted(p for p in SRC.iterdir() if p.is_dir()):
        r = herdr("check", str(HOME / "mods" / mod.name))
        print((r.stdout + r.stderr).strip())
        failed |= r.returncode != 0
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
