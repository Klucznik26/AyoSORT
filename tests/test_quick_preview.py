# SPDX-License-Identifier: GPL-3.0-only
# Copyright (C) 2026 Marek Zubrzycki (Klucznik MZ)
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from PySide6.QtGui import QColor, QImage, QPalette
from PySide6.QtWidgets import QApplication

from core.sort_theme_selector_logic import ThemeSelectorLogic
from gui.sort_quick_preview_ui import PreviewFanWidget

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
os.environ.setdefault("QT_QUICK_BACKEND", "software")


class PreviewFanTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])

    def test_fallback_keeps_preview_contract(self):
        with patch.dict(os.environ, {"AYOSORT_DISABLE_QTQUICK": "1"}):
            widget = PreviewFanWidget()
            try:
                widget.set_images(["a", "b", "c", "d", "e", "f"])
                self.assertEqual(widget.paths, ["a", "b", "c", "d", "e", "f"])
                self.assertFalse(widget.uses_quick)
                self.assertEqual(len(widget._entries()), 5)
                widget.set_current(5)
                self.assertEqual(widget._entries()[-1]["path"], "f")
                self.assertTrue(widget._entries()[-1]["selected"])
                widget.set_images([])
                self.assertEqual(widget._entries(), [])
            finally:
                widget.close()

    def test_qml_component_loads(self):
        with patch.dict(os.environ, {"AYOSORT_DISABLE_QTQUICK": "0"}), tempfile.TemporaryDirectory() as tmp:
            image = QImage(16, 16, QImage.Format.Format_RGB32)
            image.fill(0xFF123456)
            paths = [str(Path(tmp) / name) for name in ("a.png", "b.png")]
            for path in paths:
                self.assertTrue(image.save(path))
            widget = PreviewFanWidget()
            try:
                self.assertTrue(widget.uses_quick)
                widget.set_images(paths)
                self.assertEqual(len(widget._entries()), 2)
                widget.set_current(1)
                self.assertTrue(widget._entries()[1]["selected"])
                self.assertGreater(widget._root.property("requestSerial"), 0)
                widget.set_images([])
                self.assertEqual(len(widget._entries()), 0)
                self.assertTrue(widget.isHidden())
            finally:
                widget.close()

    def test_quick_background_follows_every_theme(self):
        with patch.dict(os.environ, {"AYOSORT_DISABLE_QTQUICK": "0"}):
            current = ["creative"]
            widget = PreviewFanWidget(theme_provider=lambda: ThemeSelectorLogic.get_theme(current[0]))
            try:
                self.assertTrue(widget.uses_quick)
                for code in ThemeSelectorLogic.get_theme_codes():
                    with self.subTest(theme=code):
                        current[0] = code
                        widget.refresh_style()
                        theme = ThemeSelectorLogic.get_theme(code)
                        expected = QColor(theme.get("panel_bg", ""))
                        if not expected.isValid():
                            expected = QColor(theme.get("bg_panel", ""))
                        if not expected.isValid():
                            expected = QApplication.palette().color(QPalette.ColorRole.Base)
                        self.assertEqual(widget._quick.quickWindow().color(), expected)
                        if code in ("creative", "dark", "arctic"):
                            self.assertNotEqual(widget._quick.quickWindow().color(), QColor("white"))
            finally:
                widget.close()
