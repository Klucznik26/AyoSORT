# SPDX-License-Identifier: GPL-3.0-only
# Copyright (C) 2026 Marek Zubrzycki (Klucznik MZ)
import os
import unittest

from PySide6.QtWidgets import QApplication, QComboBox

from core.sort_settings_logic import SettingsLogic
from gui.sort_batch_ui import BatchUI

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")


class BatchLayoutTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])

    def test_automatic_sort_controls_and_bottom_undo(self):
        panel = BatchUI()
        try:
            layout = panel.layout()
            self.assertIsInstance(panel.sort_mode_selector, QComboBox)
            self.assertEqual(layout.indexOf(panel.sort_mode_selector) + 1,
                             layout.indexOf(panel.btn_sort))
            self.assertEqual(layout.indexOf(panel.btn_undo), layout.count() - 1)
            self.assertEqual(layout.stretch(layout.count() - 2), 1)
            emitted = []
            panel.sort_requested.connect(emitted.append)
            panel.set_sort_enabled(True)
            panel.set_busy(True)
            panel.set_busy(False)
            self.assertFalse(panel.sort_mode_selector.isEnabled())
            self.assertFalse(panel.btn_sort.isEnabled())
            panel.btn_sort.click()
            self.assertEqual(emitted, [])
            auto = []
            panel.automatic_requested.connect(auto.append)
            panel.set_automatic_enabled(True)
            self.assertEqual(panel.sort_mode_selector.count(), 6)
            panel.sort_mode_selector.setCurrentIndex(1)
            panel.btn_sort.click()
            self.assertEqual(auto, ["orientation"])
            self.assertEqual(emitted, [])
            panel.set_busy(True)
            self.assertFalse(panel.btn_sort.isEnabled())
        finally:
            panel.close()

    def test_sort_button_label_in_all_locales(self):
        languages = SettingsLogic.get_languages()
        self.assertEqual(len(languages), 49)
        for _, code, _ in languages:
            with self.subTest(locale=code):
                strings = SettingsLogic.get_translations(code)
                self.assertTrue(strings["btn_sort"].strip())
                for mode in ("format", "orientation", "ratio", "size", "alpha", "animation"):
                    self.assertTrue(strings["auto_" + mode].strip())
        self.assertEqual(SettingsLogic.tr("btn_sort", lang_code="pl"), "Sortuj")
