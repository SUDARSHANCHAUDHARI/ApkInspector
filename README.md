<h1 align="center">ApkInspector</h1>

<p align="center">Inspects an APK/AAB</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3-3776AB?logo=python&logoColor=white" alt="Python 3">
  <img src="https://img.shields.io/badge/platform-macOS-000000?logo=apple" alt="macOS">
  <img src="https://img.shields.io/badge/version-1.0-6f42c1" alt="Version 1.0">
  <img src="https://img.shields.io/badge/license-MIT-blue" alt="MIT license">
</p>

> ⚠️ **v1.0 — written but not yet verified on-device.** Test on your machine before relying on it.

Inspects an APK/AAB: file size, applicationId/version, permissions, and (with two files) a diff of size + permissions between builds. Needs `aapt`/`aapt2` (on PATH or in Android SDK `build-tools/`, newest version picked) for package, version and permissions. Without it, or for an AAB (which `aapt dump badging` cannot read), only the size is shown and a permission diff is refused with exit code 2 instead of reporting zero changes. Stdlib only.

## Screenshot

<!-- Add a screenshot at docs/screenshot.png, then uncomment:
<p align="center"><img src="docs/screenshot.png" alt="ApkInspector screenshot" width="640"></p>
-->
_Screenshot coming soon._

## Installation

Clone the private repository, then run the documented commands from its root. Install any dependencies listed under Requirements.

```bash
git clone https://github.com/SUDARSHANCHAUDHARI/ApkInspector.git
cd ApkInspector
```

## Usage

```bash
python3 apk_inspector.py app.apk
python3 apk_inspector.py old.apk new.apk        # diff
python3 apk_inspector.py --about
```

## Requirements

- Python 3 (standard library only — no dependencies)

## Tools catalog

Part of the private [SudarshanTechLabs Tools Catalog](https://github.com/SUDARSHANCHAUDHARI/ToolsCatalog), which tracks related utilities and portfolio readiness.

## About

**ApkInspector** v1.0 — part of the SudarshanTechLabs Tools collection.

Author: Sudarshan Chaudhari · Company: SudarshanTechLabs  
© 2026 SudarshanTechLabs. All rights reserved.  
[sunny.sudarshan@gmail.com](mailto:sunny.sudarshan@gmail.com)

Licensed under the [MIT License](LICENSE).
