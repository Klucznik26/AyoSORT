# SPDX-License-Identifier: GPL-3.0-only
# Copyright (C) 2026 Marek Zubrzycki (Klucznik MZ)
import os
import unittest
from unittest.mock import patch

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QApplication, QDialog

from core.sort_settings_logic import SettingsLogic
from core.sort_theme_selector_logic import ThemeSelectorLogic
from gui.sort_cabochon_ui import CabochonOptionUI
from gui.sort_theme_selector_ui import ThemeSelectorUI

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")


class ThemeCabochonTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])

    def test_all_palettes_and_localized_names(self):
        codes = set(ThemeSelectorLogic.get_theme_codes())
        self.assertEqual(codes, {"dark", "light", "creative", "relax", "arctic", "system", "emerald"})
        self.assertEqual(ThemeSelectorLogic.get_theme("emerald")["bg_main"], "#0B1211")
        self.assertEqual(ThemeSelectorLogic.get_theme("dark")["bg_main"], "#101319")
        self.assertEqual(ThemeSelectorLogic.get_theme("creative")["bg_panel"], "#302033")
        for code in codes:
            with self.subTest(theme=code):
                self.assertEqual(ThemeSelectorLogic.get_theme(code)["name"], code)
                self.assertIn("QFrame#glassPanel", ThemeSelectorLogic.get_stylesheet(code))
        for _, language, _ in SettingsLogic.get_languages():
            with self.subTest(language=language):
                strings = SettingsLogic.get_translations(language)
                for code in codes:
                    self.assertTrue(strings["theme_" + code].strip())
        self.assertEqual(SettingsLogic.tr("theme_emerald", lang_code="pl"), "Czerń i szmaragd")

    def test_hover_select_apply_and_cancel(self):
        with patch.object(SettingsLogic, "get_theme", return_value="dark"):
            dialog = ThemeSelectorUI()
            try:
                self.assertEqual(len(dialog.options), 7)
                self.assertFalse(dialog.testAttribute(Qt.WidgetAttribute.WA_TranslucentBackground))
                self.assertEqual(dialog.minimumWidth(), 470)
                self.assertEqual(dialog.minimumHeight(), 365)
                for option in dialog.options.values():
                    self.assertIsInstance(option, CabochonOptionUI)
                    self.assertTrue(option._flag_renderer.isValid())
                    self.assertEqual(option.width(), 94)
                chosen = []
                dialog.theme_selected.connect(chosen.append)
                dialog.on_hover("emerald", "", "emerald")
                self.assertEqual(dialog.info_label.text(), dialog.names["emerald"])
                self.assertEqual(dialog.preview_theme, "dark")
                dialog.on_leave()
                self.assertEqual(dialog.info_label.text(), dialog.names["dark"])
                dialog.options["emerald"].click()
                self.assertEqual(dialog.preview_theme, "emerald")
                self.assertEqual(chosen, [])
                dialog.btn_confirm.click()
                self.assertEqual(chosen, ["emerald"])
                self.assertEqual(dialog.result(), QDialog.DialogCode.Accepted)
            finally:
                dialog.close()
            cancel = ThemeSelectorUI()
            try:
                chosen = []
                cancel.theme_selected.connect(chosen.append)
                cancel.options["light"].click()
                cancel.reject()
                self.assertEqual(chosen, [])
            finally:
                cancel.close()

    def test_existing_dark_selection_is_preserved(self):
        self.assertEqual(SettingsLogic._validated({"theme": "dark"})["theme"], "dark")
        self.assertEqual(SettingsLogic._validated({"theme": "emerald"})["theme"], "emerald")
        self.assertEqual(SettingsLogic._validated({})["theme"], "emerald")
