# SPDX-License-Identifier: GPL-3.0-only
# Copyright (C) 2026 Marek Zubrzycki (Klucznik MZ)
import os
import unittest
from unittest.mock import patch

from PySide6.QtWidgets import QApplication

from gui.sort_preview_ui import PreviewUI
from gui.sort_signature_ui import SignatureUI

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")


class SignatureTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])

    def test_signature_asset_and_animation_lifecycle(self):
        widget = SignatureUI()
        try:
            self.assertTrue(widget._renderer.isValid())
            self.assertEqual(widget.minimumHeight(), 68)
            self.assertEqual(widget.maximumHeight(), 68)
            widget.resize(250, 68)
            widget.show()
            self.app.processEvents()
            self.assertTrue(widget._idle.isActive())
            self.assertFalse(widget.grab().isNull())
            widget.hide()
            self.assertFalse(widget._idle.isActive())
            self.assertFalse(widget._frames.isActive())
        finally:
            widget.close()

    def test_preview_keeps_fan_and_file_list_with_new_footer(self):
        with patch.dict(os.environ, {"AYOSORT_DISABLE_QTQUICK": "1"}):
            widget = PreviewUI()
            try:
                self.assertIsInstance(widget.bottom_glass, SignatureUI)
                self.assertFalse(hasattr(widget, "mini_logo"))
                self.assertEqual(widget.top_glass.minimumHeight(), 155)
                self.assertEqual(widget.top_glass.maximumHeight(), 205)
                self.assertEqual(widget.bottom_glass.height(), 68)
                widget.update_files(["one.png", "two.png"], [])
                self.assertEqual(widget.file_list.count(), 2)
                self.assertIsNotNone(widget.image_fan)
            finally:
                widget.close()
