# AyoSORT 1.9.0 – Intelligent Image Sorting 🚀🖼️

[![CI](https://github.com/Klucznik26/AyoSORT/actions/workflows/ci.yml/badge.svg)](https://github.com/Klucznik26/AyoSORT/actions/workflows/ci.yml)

AyoSORT is a fast and lightweight desktop application designed for intelligent image categorization.

Built for photographers, creators, and large dataset workflows, it provides a clean, modern interface with a lightning-fast keyboard-driven sorting system.

Part of the **Ayo Ecosystem**.

---

## 📸 Interface preview (1.8.1 archive)

The screenshots below are retained from version 1.8.1 and do not show the
current 1.9.0 interface. The updated gallery is pending.

### Main Interface Themes

| Dark Theme | Light Theme | Creative Theme |
| :--------: | :---------: | :------------: |
| <img src="screenshots/dark_theme.png" alt="AyoSORT 1.8.1 — Dark theme" width="330"> | <img src="screenshots/light_theme.png" alt="AyoSORT 1.8.1 — Light theme" width="330"> | <img src="screenshots/creative_theme.png" alt="AyoSORT 1.8.1 — Creative theme" width="330"> |

| Relax Theme | Arctic Theme | System Theme |
| :---------: | :----------: | :----------: |
| <img src="screenshots/recreational_theme.png" alt="AyoSORT 1.8.1 — Relax theme" width="330"> | <img src="screenshots/arctic_theme.png" alt="AyoSORT 1.8.1 — Arctic theme" width="330"> | <img src="screenshots/system_theme.png" alt="AyoSORT 1.8.1 — System theme" width="330"> |

### Theme and Language Selection

| Theme selector | Language selector with built-in flags |
| :------------: | :------------------------------------: |
| <img src="screenshots/select_theme.png" alt="AyoSORT 1.8.1 theme selector" width="450"> | <img src="screenshots/language_selection.png" alt="AyoSORT 1.8.1 language selector with vector flags" width="450"> |

---

## 🆕 What's New in 1.9.0

* Shared 1050 × 700 client size, single 10 px outer margin, 10 px panel spacing and 270 px right column.
* Removed the bottom status bar; automatic sorting progress and completion are shown on the Sort button.
* All 64 tests passed on Fedora in 1.751 seconds at `d6e1b6b` before the version bump. See [1.9.0 development milestone](docs/RELEASE_1.9.0.md). Publication gates remain open.

## 🆕 What's New in 1.8.5

### Shared Ayo interface

* Qt Quick animated image fan with a QWidget fallback; wheel navigation and eight queue ordering modes.
* File cards synchronized with the selected image, including shared silver hover animations.
* Burnt-steel sidebar, SVG navigation icons, animated AyoSORT signature, and shared theme and language cabochons.
* Seven shared palettes, including Black & Emerald as the default for new installations.
* Destination settings moved into the settings dialog; shared styled folder picker.
* Fixed 270 px right column with elastic central workspace.

### Automatic image sorting

* Six independent batch methods: format, orientation, aspect ratio, file size, transparency and animation.
* Copies are grouped under `SORT/Automatic/<method>/<category>` without overwriting existing files or consuming the manual queue.
* Grouped undo, recovery of recorded copies after restart, background processing and progress reporting.
* EXIF-aware orientation and actual alpha-channel inspection.

See [automatic sorting](docs/AUTOMATIC_SORT.md) for the detailed behavior and limitations.

### Localization and verification

* Repaired all 49 base localization catalogs and localized shared theme, queue, action and folder-picker labels.
* All 63 tests passed on Fedora in 1.480 seconds at the pre-version-bump commit `a39d9dd`, with offscreen Qt and software Qt Quick.
* See [localization audit](docs/LOCALIZATION_AUDIT.md) and [1.8.5 release preparation record](docs/RELEASE_1.8.5.md). The full release gate is not yet closed.

## What’s New in 1.8.1

### Safer sessions and destinations

* A remembered but unavailable destination now blocks sorting instead of silently falling back beside the source.
* Large files are copied to hidden `.part` files, flushed, and only then published atomically under the final name.
* Category folder names are frozen for the lifetime of a session, even when the interface language changes.
* Files dropped from multiple folders are accepted after choosing one shared destination.
* Empty source folders clear stale recoverable sessions, while session-write failures are surfaced in the GUI.
* The language selector uses built-in vector flags and no longer depends on system emoji fonts.

## What’s New in 1.8.0

### Recoverable sessions and a professional image viewer

* The current queue, position, destination and complete undo history are saved atomically after every action.
* An interrupted session is restored automatically, including safe undo after restarting AyoSORT.
* The image viewer supports wheel zoom, panning, actual size, fit-to-window and full-screen viewing.
* File size, resolution and available EXIF camera/exposure information are shown with the preview.
* Two images can be opened side by side for detailed comparison; double-clicking the queue still promotes an image.

## What’s New in 1.7.1

### Safer and smoother sorting

* Existing files are never overwritten; a unique filename is selected automatically.
* Undo only removes the unchanged copy created by AyoSORT.
* Large copies run outside the GUI thread.
* Category folder names are validated and kept inside the `SORT` directory.

## What’s New in 1.7.0

### 🎨 Redesigned "Ayo Dark" Theme & UI Enhancements

* **Deep Emerald Aesthetics:** Fully redesigned dark interface with black-green tones and neon emerald accents (`#04E38A`)
* **Interactive Sidebar Icons:** High-quality graphical icons with alpha-cropping and hover glow effects
* **3D Flip Animations:** Smooth `QPropertyAnimation` transitions for interactive elements
* **Glassmorphism Dialogs:** Semi-transparent UI panels using RGBA styling
* **Dynamic Preview System:** Clicking files updates the central preview instantly

---

### 🌍 Massive Localization (i18n) Overhaul

* **49 Language Catalogs:** Shared localization keys and terminology; see the current audit for verification status
* **Locale Identifiers:** Standardized application locale codes, including compatibility identifiers
* **Unified Translation Keys:** Consistent keys across all `.json` files
* **Improved Language Selector Layout:** Clean grid-based UI

---

## 🚀 Key Features

### ⚡ Lightning-fast Workflow

* **Keyboard Sorting:**
  `1` → Good
  `2` → Average
  `3` → Bad

* **Drag & Drop Support:**
  Load files or folders instantly

* **Automatic Folder Structure:**
  Creates:

  ```
  SORT/
    ├── Good
    ├── Average
    └── Bad
  ```

---

### 🧠 Modern Smart Interface

🎴 **Preview Fan System**
Dynamic queue visualization for upcoming images

🎨 **Smooth Visual Feedback**
Color-based transitions during sorting

🧠 **Intelligent UI Behavior**

* Instant preview switching
* Clean workflow continuity
* Minimal friction interaction

---

## 🎨 Themes

* Dark Theme
* Light Theme
* Relax Theme
* Creative Theme
* System Theme
* Arctic Theme
* Black & Emerald Theme

All dialogs use non-native Qt rendering for full styling and localization control.

---

## 🌍 Supported Languages (49)

|                  |                |                    |                 |
| ---------------- | -------------- | ------------------ | --------------- |
| 🇦🇱 Albanian    | 🇳🇱 Dutch     | 🇮🇪 Irish         | 🇵🇹 Portuguese |
| 🇦🇲 Armenian    | 🇬🇧 English   | 🇮🇹 Italian       | 🇷🇴 Romanian   |
| 🇦🇿 Azerbaijani | 🇪🇪 Estonian  | 🇯🇵 Japanese      | 🇷🇸 Serbian    |
| 🇪🇸 Basque      | 🇫🇮 Finnish   | 🇰🇿 Kazakh        | 🇸🇰 Slovak     |
| 🇧🇦 Bosnian     | 🇫🇷 French    | 🇱🇻 Latvian       | 🇸🇮 Slovenian  |
| 🇧🇬 Bulgarian   | 🇪🇸 Galician  | 🇱🇹 Lithuanian    | 🇪🇸 Spanish    |
| 🇦🇩 Catalan     | 🇬🇪 Georgian  | 🇱🇺 Luxembourgish | 🇰🇪 Swahili    |
| 🇫🇷 Corsican    | 🇩🇪 German    | 🇲🇰 Macedonian    | 🇸🇪 Swedish    |
| 🇭🇷 Croatian    | 🇬🇷 Greek     | 🇲🇹 Maltese       | 🇹🇷 Turkish    |
| 🇨🇿 Czech       | 🇭🇺 Hungarian | 🇳🇴 Norwegian     | 🇺🇦 Ukrainian  |
| 🇩🇰 Danish      | 🇮🇸 Icelandic | 🇵🇱 Polish        | 🇮🇳 Hindi      |
| 🇲🇪 Montenegrin | 🇲🇩 Moldovan  | 🇹🇯 Tajik         | 🇺🇿 Uzbek      |
| 🌍 Interslavic  |                |                    |                 |

---

## 🏗️ Architecture

* Modular GUI structure
* Shared theme palettes and stylesheet system
* Qt Quick/QML preview fan with QWidget fallback
* Separate automatic classification and session logic
* Internal Qt translation layer
* Non-native Qt dialogs
* `pathlib`-based file handling
* Clean event loop design

---

## 🛠 Technology

* Python 3.10+
* PySide6 (Qt for Python), Qt Quick/QML
* Pillow for image metadata and classification
* Developed on Linux (Fedora / openSUSE)
* GitHub Actions CI with Ruff and pytest on Python 3.10 and 3.12

---

## 🌌 Ayo Ecosystem

* [**AyoARCH**](https://github.com/Klucznik26/AyoARCHI) – ZIP image viewer
* [**AyoCONVERT**](https://github.com/Klucznik26/AyoCONVERT) – file conversion tool
* [**AyoSORT**](https://github.com/Klucznik26/AyoSORT) – intelligent image categorization
* [**AyoMONITOR**](https://github.com/Klucznik26/AyoMONITOR) – system monitoring tool
* **AyoHUB** *(Coming Soon)* – a unified interface connecting all Ayo apps

<br><img src="screenshots/early_version_of_AyoHUB.png" width="600">

More projects:
👉 https://klucznik26.github.io/AyoWWW/

---

## 📥 Installation

### 1️⃣ Clone repository

```bash
git clone https://github.com/Klucznik26/AyoSORT.git
cd AyoSORT
```

### 2️⃣ Install dependencies

```bash
python -m pip install -r requirements.txt
```

### 3️⃣ Run application

```bash
python AyoSort.py
```

### Build a clean release archive

```bash
python tools/build_release.py
```

The archive is created in `dist/` without Git metadata, tests, Python caches, Ruff caches, or previous build artifacts.

---

## License

Copyright (C) 2026 Marek Zubrzycki (Klucznik MZ)

AyoSORT is licensed under the **GNU General Public License v3.0 only**
(`GPL-3.0-only`). See [LICENSE](LICENSE) for the full license text.

---

👉 "Start sorting your images instantly"
👉 "Fast workflow, zero friction"
