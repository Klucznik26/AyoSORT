# AyoSORT localization audit

Date: 2026-12-05. Baseline: `6235d1a` (experiment/qtquick).
The audit began on version 1.8.1; the repaired catalogs are included in 1.8.5.

## Findings and repairs

The baseline had 49 base JSON files with 128 entries each; no missing base
keys compared with English, but all 47 locales other than English and Polish
contained untranslated full messages. Fifteen had substantial English UI
sections. The completion message incorrectly claimed that files were moved.
The invalid category name error had no catalog entry.

All 49 base catalogs were repaired. Common terminology and language names
were aligned with AyoUP's catalogs (commit `6ad8110`), with targeted
SORT-specific translations for completion, undo, comparison, session recovery,
category validation, drag-and-drop and missing base UI sections. Legacy viewer
labels reuse the existing localized button names. Added four Qt file-system
headers and localized six navigation tooltips in each locale. Category
validation no longer appends an untranslated validation exception. OS errors
may still include system-generated diagnostic text.

## Inventory

- 49 base catalogs, 133 entries each (6,517 raw entries).
- Four auxiliary catalogs: 7 theme names, 7 action names, 4 queue names,
  6 file-dialog labels per locale (1,176 raw entries).
- The effective settings translation map contains 147 keys per locale; four
  queue-order labels are read separately. Six theme names overlap the base
  catalogs by design.
- 49 locales were checked in three repository-read batches for base key parity
  and placeholder parity after the initial repairs. Remaining English About
  labels and two Maltese language labels were then corrected; regression tests
  include explicit allowances for same-spelling cognates and language names.
- Directory headers and navigation now consume localized labels without changing
  sorting logic.

## Release gate status

AI-assisted catalog repair and structural review, **not native-speaker
certification**. Fedora/Qt offscreen run at `46181bc`: 63 tests executed in 1.710 s.
All localization regression tests and directory header/navigation tests passed.
The overall suite reported seven subtest errors in a single older Qt Quick
background test, caused by calling the nonexistent QQuickWidget.clearColor()
getter. The test now uses QQuickWidget.quickWindow().color(); the corrected
full suite was rerun on Fedora at `a39d9dd`: 63/63 passed in 1.480 s.
No application behavior was changed by that fix. The mandatory release gate remains open:
launch each locale, review wording/terminology and layout
including long labels and Hindi glyph coverage. Review Qt-generated context
menus, message box buttons and platform/OS diagnostic strings separately;
they are not all controlled by the application catalogs. Stable English
automatic-output directory names are an intentional filesystem convention.
No AppImage or tag change was made.

```bash
QT_QPA_PLATFORM=offscreen QT_QUICK_BACKEND=software python3 -m unittest discover -s tests -v
```
