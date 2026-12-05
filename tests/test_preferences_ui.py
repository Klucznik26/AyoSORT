# SPDX-License-Identifier: GPL-3.0-only
# Copyright (C) 2026 Marek Zubrzycki (Klucznik MZ)
import os
import unittest
from unittest.mock import patch

from PySide6.QtWidgets import QApplication, QDialog

from core.sort_settings_logic import SettingsLogic
from core.sort_theme_selector_logic import ThemeSelectorLogic
from gui.sort_batch_ui import BatchUI
from gui.sort_preferences_ui import SortPreferencesUI
from gui.sort_settings_ui import SettingsUI

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")


class PreferencesTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])

    def test_sidebar_gear_opens_preferences_not_theme_selector(self):
        with patch("gui.sort_preferences_ui.SortPreferencesUI") as preferences, \
                patch("gui.sort_theme_selector_ui.ThemeSelectorUI") as selector:
            sidebar = SettingsUI("1.8.1")
            try:
                sidebar.btn_theme.click()
                preferences.assert_called_once()
                args, kwargs = preferences.call_args
                self.assertEqual(args, (sidebar,))
                self.assertEqual(kwargs['theme_action'], sidebar.show_theme_dialog)
                self.assertEqual(kwargs['destination_provider'], sidebar.destination_info)
                self.assertTrue(callable(kwargs['destination_action']))
                preferences.return_value.exec.assert_called_once()
                selector.assert_not_called()
            finally:
                sidebar.close()

    def test_preferences_theme_button_opens_child_and_refreshes(self):
        current = ["dark"]
        parents = []

        def theme_action(parent):
            parents.append(parent)
            current[0] = "light"

        dialog = SortPreferencesUI(
            theme_action=theme_action,
            translate=lambda key: SettingsLogic.tr(key, lang_code="pl"),
            theme_provider=lambda: ThemeSelectorLogic.get_theme(current[0]),
        )
        try:
            self.assertEqual(dialog.windowTitle(), "Ustawienia")
            self.assertEqual(dialog.theme_button.text(), "Wybierz motyw…")
            first_style = dialog.styleSheet()
            dialog.theme_button.click()
            self.assertEqual(parents, [dialog])
            self.assertNotEqual(dialog.styleSheet(), first_style)
            self.assertEqual(dialog.result(), QDialog.DialogCode.Rejected)
            dialog.close_button.click()
            self.assertEqual(dialog.result(), QDialog.DialogCode.Accepted)
        finally:
            dialog.close()

    def test_theme_selector_is_parented_to_preferences(self):
        sidebar = SettingsUI("1.8.1")
        dialog = SortPreferencesUI(sidebar, theme_action=sidebar.show_theme_dialog)
        try:
            with patch("gui.sort_theme_selector_ui.ThemeSelectorUI") as selector:
                dialog.theme_button.click()
                selector.assert_called_once_with(dialog)
                selector.return_value.exec.assert_called_once()
        finally:
            dialog.close()
            sidebar.close()

    def test_destination_controls_live_only_in_preferences(self):
        batch = BatchUI()
        sidebar = SettingsUI("1.8.1")
        sidebar.set_destination_info("/source/SORT", False, ["Dobre", "Średnie", "Słabe"], True)
        parents = []

        def choose(parent):
            parents.append(parent)
            sidebar.set_destination_info("/destination/SORT", True, ["Dobre", "Średnie", "Słabe"], True)

        dialog = SortPreferencesUI(
            sidebar, translate=lambda key: SettingsLogic.tr(key, lang_code="pl"),
            destination_provider=sidebar.destination_info, destination_action=choose,
        )
        try:
            self.assertFalse(hasattr(batch, "destination_panel"))
            self.assertFalse(hasattr(batch, "btn_create_catalog"))
            self.assertEqual(dialog.destination_path.text(), "/source/SORT")
            dialog.btn_create_catalog.click()
            self.assertEqual(parents, [dialog])
            self.assertEqual(dialog.destination_path.text(), "/destination/SORT")
            self.assertIn("Wybrane miejsce docelowe", dialog.destination_mode.text())
        finally:
            dialog.close()
            sidebar.close()
            batch.close()
