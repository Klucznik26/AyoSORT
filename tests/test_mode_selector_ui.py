# SPDX-License-Identifier: GPL-3.0-only
# Copyright (C) 2026 Marek Zubrzycki (Klucznik MZ)
import os
import unittest
from unittest.mock import patch

from PySide6.QtGui import QColor, QPalette
from PySide6.QtWidgets import QApplication, QFrame

from core.sort_theme_selector_logic import ThemeSelectorLogic
from gui.sort_mode_selector_ui import SortModeSelector

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")


class ModeSelectorTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])

    def test_popup_colors_and_hover_lifecycle(self):
        current = ["creative"]
        combo = SortModeSelector(theme_provider=lambda: ThemeSelectorLogic.get_theme(current[0]))
        combo.addItems(["Format", "Orientation", "Ratio", "Size", "Transparency", "Animation"])
        combo.resize(200, 36)
        combo.show()
        try:
            for code in ThemeSelectorLogic.get_theme_codes():
                current[0] = code
                combo.setStyleSheet(ThemeSelectorLogic.get_stylesheet(code))
                combo.showPopup()
                self.app.processEvents()
                view = combo.popup_view
                expected = QColor(ThemeSelectorLogic.get_theme(code)["field_alt_bg"])
                if not expected.isValid():
                    expected = self.app.palette().color(QPalette.ColorRole.Base)
                self.assertEqual(view.window().palette().color(QPalette.ColorRole.Window), expected)
                if isinstance(view.window(), QFrame):
                    self.assertEqual(view.window().frameShape(), QFrame.Shape.NoFrame)
                view._set_hover(1)
                self.assertTrue(view._hover_timer.isActive())
                with patch("gui.sort_mode_selector_ui.paint_silver_orbit") as orbit:
                    self.assertFalse(view.viewport().grab().isNull())
                    self.assertTrue(orbit.called)
                combo.hidePopup()
                self.assertFalse(view._hover_timer.isActive())
                self.assertEqual(view.hover_row, -1)
        finally:
            combo.hidePopup()
            combo.close()
