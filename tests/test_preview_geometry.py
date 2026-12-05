# SPDX-License-Identifier: GPL-3.0-only
# Copyright (C) 2026 Marek Zubrzycki (Klucznik MZ)
"""Shared Ayo right column dimensions and responsive central viewer."""
import os
import unittest
from unittest.mock import patch

from PySide6.QtWidgets import QApplication

from gui.sort_workspace_ui import SortWorkspaceUI

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")


class PreviewGeometryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])

    def test_right_column_geometry_stays_fixed_on_resize(self):
        with patch.dict(os.environ, {"AYOSORT_DISABLE_QTQUICK": "1"}):
            widget = SortWorkspaceUI("1.8.1")
            try:
                panel = widget.preview_ui
                self.assertEqual(panel.minimumWidth(), 270)
                self.assertEqual(panel.maximumWidth(), 270)
                self.assertEqual(panel.layout().spacing(), 10)
                self.assertEqual(panel.layout().getContentsMargins(), (10, 10, 10, 10))
                self.assertEqual(widget.layout().getContentsMargins(), (10, 10, 10, 10))
                for child in (panel.top_glass, panel.mid_glass):
                    self.assertEqual(child.objectName(), "glassPanel")
                    self.assertEqual(child.layout().getContentsMargins(), (8, 8, 8, 8))
                widget.resize(1050, 700)
                widget.show()
                self.app.processEvents()
                first_viewer_width = widget.file_drop_ui.width()
                for width, height in ((1050, 700), (1300, 800), (1500, 900)):
                    widget.resize(width, height)
                    self.app.processEvents()
                    self.assertEqual(panel.width(), 270)
                    self.assertEqual(panel.bottom_glass.height(), 68)
                    self.assertGreaterEqual(panel.top_glass.height(), 155)
                    self.assertLessEqual(panel.top_glass.height(), 205)
                    self.assertEqual(panel.top_glass.width(), panel.mid_glass.width())
                    self.assertEqual(panel.mid_glass.width(), panel.bottom_glass.width())
                    self.assertEqual(panel.layout().stretch(1), 1)
                self.assertGreater(widget.file_drop_ui.width(), first_viewer_width)
            finally:
                widget.close()
