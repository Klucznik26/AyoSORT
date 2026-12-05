# SPDX-License-Identifier: GPL-3.0-only
# Copyright (C) 2026 Marek Zubrzycki (Klucznik MZ)
import os
import unittest
from unittest.mock import patch

from PySide6.QtWidgets import QApplication

from core.sort_theme_selector_logic import ThemeSelectorLogic
from gui.sort_settings_ui import SettingsUI

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")


class SteelPanelTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])

    def test_all_sidebar_icons_load(self):
        widget = SettingsUI("1.8.1")
        try:
            widget._load_icons()
            for button in (widget.btn_info, widget.btn_language, widget.btn_theme, widget.btn_close):
                self.assertFalse(button.icon().isNull(), button.toolTip())
        finally:
            widget.close()

    def test_sidebar_fallback_preserves_controls(self):
        with patch.dict(os.environ, {"AYOSORT_STEEL": "0"}):
            widget = SettingsUI("1.8.1")
            try:
                for code in ThemeSelectorLogic.get_theme_codes():
                    widget.apply_theme(ThemeSelectorLogic.get_theme(code))
                    self.assertIsNone(widget._steel_background)
                self.assertEqual(widget.width(), 60)
                self.assertTrue(all(button.property("sortSidebarOrbit") for button in (
                    widget.btn_info, widget.btn_language, widget.btn_theme, widget.btn_close
                )))
                closed = []
                widget.close_requested.connect(lambda: closed.append(True))
                widget.btn_close.click()
                self.assertEqual(closed, [True])
            finally:
                widget.close()
