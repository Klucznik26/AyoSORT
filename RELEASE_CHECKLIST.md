# Ayo Ecosystem — Release Checklist

Standard v1.1 · 2026-12-05

This checklist is the definition of release readiness for desktop applications in the Ayo Ecosystem (AyoUP, AyoCONVERT, AyoARCHI, AyoSORT, AyoMONITOR and AyoHUB). Use it for every new release, including maintenance releases. Keep a fresh, version-specific copy or release record; a checked item from an older release is not evidence for a new one.

**Release rule:** All applicable pre-release checks must pass before publishing. The full translation audit, AyoHUB integration readiness and shared geometry compliance are mandatory release gates. They cannot be replaced by a superficial file-count check, visual resemblance or a future TODO. Record the tested commit, platform, results, and remaining limitations. A failed or unverified requirement blocks release; any genuinely inapplicable item needs an explicit written reason and maintainer approval. Do not mark checks complete without evidence. Publication and website updates are verified after the pre-release gate.

## 1. Code, architecture and integration

- [ ] **Code and data safety:** review changes, error paths, resource lifetimes, settings migration, recovery and protection of user data; verify cancellation and failures relevant to the application.
- [ ] **Modular architecture:** separate processing/business logic, state, settings, and GUI; keep reusable functionality independent of the standalone window.
- [ ] **AyoHUB integration readiness (mandatory):** expose a documented, versioned module/API contract, with explicit inputs, outputs, errors, lifecycle, progress and cancellation where applicable. Modules must be importable without launching a standalone GUI or creating a second application instance. Test standalone and embedded/module use, cleanup and repeated initialization. AyoHUB itself must test hosting and lifecycle of modules. This does not claim that a future Hub protocol or actual integration is already implemented.

## 2. Shared interface

- [ ] **Shared geometry and panel interchangeability (mandatory):** verify the following dimensions in Qt logical pixels for standalone windows and embedded AyoHUB modules. The host owns the outer margin, so embedded modules must not add another outer margin or reserve a permanent empty status strip. Use the same slot dimensions wherever the corresponding panel is present; document any intentionally absent slot rather than adding a dummy control.

  | Element | Standard |
  | --- | ---: |
  | Standalone initial and minimum client size | 1050 × 700 |
  | Narrow left sidebar | 60 wide |
  | Control column | 200 wide |
  | Right column | 270 wide |
  | Top right panel | 155–205 high |
  | Middle right panel | Expands to fill |
  | Animated signature | 68 high |
  | Outer margin | 10 on each side, once only |
  | Inter-panel spacing | 10 |
  | Central workspace | Expands to fill |

  - [ ] Measure actual widget geometry after layout activation at 1050 × 700 and larger window sizes; check panel alignment, fixed slot widths and elastic regions, with all seven themes and representative long translations. Verify logical-pixel behavior at supported display scaling factors.
  - [ ] Embed and replace applicable panels in a host test without creating another application instance or standalone window; confirm no duplicated outer margins, clipped controls, or unused permanent status-bar space. Show progress and status within the applicable panel or an equivalent non-reserving host mechanism.
  - [ ] Record geometry measurements and test evidence for the tested commit. Matching declared window sizes alone is not sufficient.

- [ ] **Qt Quick:** use Qt Quick/QML where it demonstrably benefits rendering or interaction; test graphics compatibility, software rendering and fallback where provided. Retain safe separation from core operations.
- [ ] **Visual identity:** standardized sidebar, icons, hover effects and animated application signature consistent with the shared Ayo design.
- [ ] **Seven themes:** Dark, Light, Creative, Relax, Arctic, System, and Emerald (Black & Emerald); check contrast, readability and system palette behavior.
- [ ] **Theme selector:** shared cabochon design, localized labels, active selection, keyboard navigation and cancel behavior.
- [ ] **Language selector:** shared 7 × 7 grid of 49 language cabochons, bundled vector flags, active selection, localized/native language names, hover, keyboard and cancel behavior; no dependency on emoji fonts.

## 3. Localization — mandatory release gate

- [ ] **Full audit of all 49 supported languages:** complete the checks below for every locale, including the reference locale. Automated structural validation alone is insufficient.
  - [ ] Identical required translation keys; no missing, obsolete or duplicate keys; valid UTF-8/JSON and correct locale mapping.
  - [ ] No unintended fallback text, hard-coded visible strings, untranslated English fragments or accidental duplicates of source text. Allow intentional product names and technical terms with documented reasons.
  - [ ] Verify placeholders, plural forms where used, format specifiers, escaping, line breaks, accelerators, markup, units and dynamic values; exercise substitutions.
  - [ ] Review actual linguistic meaning, spelling, grammar, idiomatic phrasing and technical terminology in context, including errors, tooltips, dialogs and settings. Record reviewer/method and unresolved language uncertainties; do not describe automated or AI-assisted review as native-speaker certification.
  - [ ] Align common terminology, theme names, button labels and messages with the other Ayo applications.
  - [ ] Run the interface in each locale; verify fonts, glyphs, script direction where applicable, long strings, clipping, wrapping, dialog sizes, and runtime language switching.
  - [ ] Record per-locale results and fix/retest all blocking defects before approval.

## 4. Verification and distribution

- [ ] **Tests:** automated functional, regression and integration tests plus manual GUI smoke tests; record commands, counts, failures, operating system, Qt version and tested commit.
- [ ] **Documentation:** README, release notes, screenshots, installation and module/API documentation reflect the intended version; known limitations are explicit.
- [ ] **AppImage:** build a reproducible documented Linux package without requiring a project-local .venv; verify dependencies, Qt Quick resources, icons, translations, launch, core operations and checksum of the actual release artifact. Record supported platforms and compatibility limits. Test on a clean supported environment as well as the development machine.
- [ ] **Pre-release approval:** all applicable items above have been verified; version, tag target and artifact agree. Record any approved non-applicable items before publishing.
- [ ] **GitHub release:** publish the approved version, tag, artifact, checksum and release notes; verify download and published file integrity.
- [ ] **AyoWWW:** update public project metadata, version, icon and download link as applicable; verify deployment and actual public page. Do not publish private project details without approval.

## Release evidence

| Field | Value |
| --- | --- |
| Application / target version | |
| Tested commit / release tag | |
| Test environment / Qt version | |
| Automated and manual test results | |
| Localization audit report (49 locales) | |
| AyoHUB module/API documentation and test evidence | |
| Shared geometry measurements / embedded-panel test evidence | |
| AppImage SHA-256 / test environment | |
| Approved non-applicable items / limitations | |
| Maintainer approval / date | |
| GitHub release / AyoWWW deployment | |

This is a process standard, not a claim that existing releases satisfy every requirement. Apply it to the next release and keep evidence with the relevant project.
