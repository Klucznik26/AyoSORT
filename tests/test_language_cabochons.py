# SPDX-License-Identifier: GPL-3.0-only
import os
import unittest

from PySide6.QtWidgets import QApplication, QDialog

from core.sort_settings_logic import SettingsLogic
from gui.sort_settings_language_ui import SettingsLanguageOptionUI, SettingsLanguageUI

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")


class LanguageCabochonTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])

    def test_all_flags_and_selection(self):
        dialog = SettingsLanguageUI(current_theme="dark", current_language="pl")
        try:
            buttons = {button.code: button for button in dialog.findChildren(SettingsLanguageOptionUI)}
            self.assertEqual(len(buttons), len(SettingsLogic.get_languages()))
            self.assertEqual(len(buttons), 49)
            self.assertTrue(all(button._flag_renderer.isValid() for button in buttons.values()))
            self.assertTrue(buttons["pl"]._selected)
            self.assertFalse(buttons["en"]._selected)
            selected = []
            dialog.language_selected.connect(selected.append)
            buttons["en"].click()
            self.assertEqual(selected, ["en"])
            self.assertEqual(dialog.result(), QDialog.DialogCode.Accepted)
        finally:
            dialog.close()

    def test_cancel_does_not_select(self):
        dialog = SettingsLanguageUI(current_theme="system", current_language="en")
        try:
            dialog.reject()
            self.assertIsNone(dialog.selected_language)
        finally:
            dialog.close()
