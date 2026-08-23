#!/usr/bin/env python3
"""
apk_inspector.py — ApkInspector (SudarshanTechLabs)   [UNVERIFIED — test on your Mac]

Inspects an APK/AAB: file size, applicationId/version, permissions, and (with two files)
a diff of size + permissions between builds. Uses `aapt`/`aapt2` if on PATH; falls back to
unzip for size only. Stdlib only.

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
            hits = sorted(base.glob(f"build-tools/*/{name}"))
            if hits:
                return str(hits[-1])  # newest build-tools
    return ""


def aapt_badging(apk: Path) -> str:
    tool = find_aapt()
    if not tool:
        return ""
    return subprocess.run([tool, "dump", "badging", str(apk)],
                          capture_output=True, text=True).stdout


def info(apk: Path) -> dict:
    d = {"size": apk.stat().st_size, "package": "?", "version": "?", "perms": set()}
    b = aapt_badging(apk)
    m = re.search(r"package: name='([^']+)' versionCode='([^']*)' versionName='([^']*)'", b)
    if m:
        d["package"] = m.group(1)
        d["version"] = f"{m.group(3)} ({m.group(2)})"
    d["perms"] = set(re.findall(r"uses-permission: name='([^']+)'", b))
    return d


def human(n): return f"{n/1024/1024:.2f} MB" if n >= 1024*1024 else f"{n//1024} KB"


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
    print(f"    permissions: {len(i1['perms'])}")
    if not a.apk2:
        for pm in sorted(i1["perms"]):
            print(f"      {pm}")
        print()
        return
    p2 = Path(a.apk2); i2 = info(p2)
    print(f"  {p2.name}")
    print(f"    size: {human(i2['size'])}  ({'+' if i2['size']>=i1['size'] else ''}{human(i2['size']-i1['size'])})")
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
