#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
# Copyright (C) 2026 Marek Zubrzycki (Klucznik MZ)

import sys

from PySide6.QtGui import QFontDatabase
from PySide6.QtWidgets import QApplication

from core.sort_version import APP_VERSION


def main():
    app = QApplication(sys.argv)
    app.setApplicationName("AyoSORT")
    app.setApplicationVersion(APP_VERSION)
    font = app.font()
    families = set(QFontDatabase.families())
    preferred = ["DejaVu Sans", "Noto Sans", "Liberation Sans"]
    chosen = next((name for name in preferred if name in families), None)
    if chosen:
        font.setFamily(chosen)
        app.setFont(font)

    from gui.sort_main_ui import MainUI
    from gui.sort_silver_orbit_ui import install_silver_orbit

    install_silver_orbit(app)

    window = MainUI()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
