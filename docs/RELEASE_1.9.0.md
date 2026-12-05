# AyoSORT 1.9.0 — development milestone

Date: 2026-12-05

- Branch: `experiment/qtquick` (unchanged).
- Tested functional baseline: `d6e1b6b867363fdaef1818d7b8040ee7595c231c`.
- Fedora; exact Python/Qt versions not recorded.
- Command: `QT_QPA_PLATFORM=offscreen QT_QUICK_BACKEND=software python3 -m unittest discover -s tests -v`.
- Maintainer result: 64 tests, 1.751 s, OK, no skips.
- Maintainer visually confirmed the corrected bottom margin after removing the status bar.
- Version-only preparation: repeat the full suite after this commit, including version consistency.
- Common geometry aligned with AyoUP and AyoMONITOR; full measured standalone/embedded geometry and AyoHUB lifecycle evidence remain pending.
- Full linguistic and visual review of all locales, updated screenshots, AppImage and clean-environment testing, checksum, release approval, tag, publication and AyoWWW deployment remain pending under [RELEASE_CHECKLIST.md](../RELEASE_CHECKLIST.md).

This is a synchronized development version, not approval for public release.
