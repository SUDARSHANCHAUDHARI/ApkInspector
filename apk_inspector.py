#!/usr/bin/env python3
"""
apk_inspector.py — ApkInspector (SudarshanTechLabs)   [UNVERIFIED — test on your Mac]

Inspects an APK (or an AAB's size only): file size, applicationId/version, permissions, and
(with two files) a diff of size + permissions between builds. Needs `aapt`/`aapt2` (PATH or
Android SDK build-tools) for package/version/permissions; without it, or for an AAB (refused by
name, aapt cannot read it), only size is shown and a permission diff is refused (exit 2).
Stdlib only.

Usage:
  python3 apk_inspector.py app.apk
  python3 apk_inspector.py old.apk new.apk        # diff
  python3 apk_inspector.py --about
"""
import re
import sys
import shutil
import argparse
import subprocess
from pathlib import Path

ABOUT = ("\n  ApkInspector v1.0\n  Author:  Sudarshan Chaudhari\n  Company: SudarshanTechLabs\n"
         "  © 2026 SudarshanTechLabs. All rights reserved.\n  sunny.sudarshan@gmail.com\n")


def build_tools_version(tool: Path) -> tuple:
    # "34.0.0" -> (34, 0, 0), so 10.0.0 sorts after 9.0.0 (string order would not).
    return tuple(int(n) for n in re.findall(r"\d+", tool.parent.name))


def find_aapt() -> str:
    import os
    for name in ("aapt2", "aapt"):
        p = shutil.which(name)
        if p:
            return p
    bases = [Path.home() / "Library/Android/sdk"]
    if os.environ.get("ANDROID_HOME"):
        bases.append(Path(os.environ["ANDROID_HOME"]))
    for base in bases:
        for name in ("aapt2", "aapt"):
            hits = sorted(base.glob(f"build-tools/*/{name}"), key=build_tools_version)
            if hits:
                return str(hits[-1])  # newest build-tools
    return ""


def aapt_badging(apk: Path) -> tuple:
    """Return (badging output, error message). The error is "" on success."""
    if apk.suffix.lower() == ".aab":
        return "", "AAB not supported: aapt cannot read it; use `bundletool dump manifest --bundle` or a built APK"
    tool = find_aapt()
    if not tool:
        return "", "aapt/aapt2 not found (install Android SDK build-tools or add it to PATH)"
    # Absolute path: a file named "-x.apk" must not be read by aapt as an option.
    try:
        r = subprocess.run([tool, "dump", "badging", str(apk.absolute())], capture_output=True,
                           text=True, errors="replace", timeout=120)
    except (OSError, subprocess.TimeoutExpired) as e:
        return "", f"{Path(tool).name} dump badging failed: {e}"
    if r.returncode != 0 or "package:" not in r.stdout:
        reason = r.stderr.strip().splitlines()[0] if r.stderr.strip() else "no package line in output"
        return "", f"{Path(tool).name} dump badging failed: {clean(reason)}"
    return r.stdout, ""


def clean(s: str) -> str:
    # Manifest strings come from the APK author: drop ESC/CR/etc. so they cannot rewrite the terminal.
    return "".join(c if c.isprintable() else "?" for c in s)


def info(apk: Path) -> dict:
    d = {"size": apk.stat().st_size, "package": "?", "version": "?", "perms": set()}
    b, d["error"] = aapt_badging(apk)
    m = re.search(r"package: name='([^']+)' versionCode='([^']*)' versionName='([^']*)'", b)
    if m:
        d["package"] = clean(m.group(1))
        d["version"] = clean(f"{m.group(3)} ({m.group(2)})")
    d["perms"] = {clean(p) for p in re.findall(r"uses-permission: name='([^']+)'", b)}
    return d


def human(n):
    sign = "-" if n < 0 else ""
    n = abs(n)
    return f"{sign}{n/1024/1024:.2f} MB" if n >= 1024*1024 else f"{sign}{n//1024} KB"


def main():
    if "--about" in sys.argv:
        print(ABOUT); return
    ap = argparse.ArgumentParser(description="ApkInspector — size/permissions/diff")
    ap.add_argument("apk")
    ap.add_argument("apk2", nargs="?")
    a = ap.parse_args()
    p1 = Path(a.apk)
    if not p1.is_file():
        print(f"not found: {p1}"); sys.exit(1)
    i1 = info(p1)
    print(f"\n  {p1.name}")
    print(f"    size: {human(i1['size'])}  package: {i1['package']}  version: {i1['version']}")
    if i1["error"]:
        print(f"    permissions: unknown ({i1['error']})", file=sys.stderr)
    else:
        print(f"    permissions: {len(i1['perms'])}")
    if not a.apk2:
        for pm in sorted(i1["perms"]):
            print(f"      {pm}")
        print()
        return
    p2 = Path(a.apk2)
    if not p2.is_file():
        print(f"not found: {p2}"); sys.exit(1)
    i2 = info(p2)
    print(f"  {p2.name}")
    print(f"    size: {human(i2['size'])}  ({'+' if i2['size']>=i1['size'] else ''}{human(i2['size']-i1['size'])})")
    errors = [f"{p.name}: {i['error']}" for p, i in ((p1, i1), (p2, i2)) if i["error"]]
    if errors:
        print("\n  permissions NOT compared:", file=sys.stderr)
        for e in errors:
            print(f"      {e}", file=sys.stderr)
        sys.exit(2)
    added = i2["perms"] - i1["perms"]
    removed = i1["perms"] - i2["perms"]
    print(f"\n  permissions added ({len(added)}):")
    for pm in sorted(added):
        print(f"      + {pm}")
    print(f"  permissions removed ({len(removed)}):")
    for pm in sorted(removed):
        print(f"      - {pm}")
    print()


if __name__ == "__main__":
    main()
