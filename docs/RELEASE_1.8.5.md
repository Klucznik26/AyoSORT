# AyoSORT 1.8.5 — release preparation record

Date: 2026-12-05

- Target version: 1.8.5.
- Development branch: `experiment/qtquick`.
- Tested functional baseline: `a39d9dd388e39df18eed6b7bb91ea69831425ea1`.
- Fedora, Python/PySide6; exact versions not provided in the test log.
- Command: `QT_QPA_PLATFORM=offscreen QT_QUICK_BACKEND=software python3 -m unittest discover -s tests -v`.
- Maintainer-provided result: 63 tests, 1.480 seconds, OK.
- Version-bump commit: rerun tests, including the new version-consistency test.
- Localization: 49 catalogs repaired and structural/runtime checks passed; visual and linguistic review remains open.
- Geometry: right-column resize regression passed; complete shared geometry and embedded host tests remain open.
- AyoHUB: versioned integration contract and lifecycle verification remain open.
- Documentation: prior screenshots explicitly marked as historical; new gallery pending.
- AppImage, clean-environment testing, checksum, release tag, publishing and AyoWWW deployment: pending.

This is a versioned development milestone, not approval to publish. The mandatory
gates in [RELEASE_CHECKLIST.md](../RELEASE_CHECKLIST.md) remain applicable.
