# SPDX-License-Identifier: GPL-3.0-only
# Copyright (C) 2026 Marek Zubrzycki (Klucznik MZ)
import os
import unittest

from PySide6.QtCore import QSize, Qt
from PySide6.QtWidgets import QApplication, QFileDialog, QToolButton, QWidget

from core.sort_settings_logic import SettingsLogic
from core.sort_theme_selector_logic import ThemeSelectorLogic
from gui.sort_dialog_title_ui import FileDialogTitleBar
from gui.sort_file_dialog_ui import create_directory_dialog

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")


class DirectoryDialogTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])

    def test_shared_title_and_navigation_for_every_theme(self):
        parent = QWidget()
        try:
            for theme in ThemeSelectorLogic.get_theme_codes():
                with self.subTest(theme=theme):
                    dialog = create_directory_dialog(
                        parent, "dialog_create_title", "dialog_create_accept",
                        theme_name=theme,
                        translate=lambda key: SettingsLogic.tr(key, lang_code="pl"),
                    )
                    try:
                        self.assertIs(dialog.parentWidget(), parent)
                        self.assertTrue(dialog.windowFlags() & Qt.WindowType.FramelessWindowHint)
                        self.assertTrue(dialog.testOption(QFileDialog.Option.DontUseNativeDialog))
                        self.assertTrue(dialog.testOption(QFileDialog.Option.ShowDirsOnly))
                        self.assertEqual(dialog.fileMode(), QFileDialog.FileMode.Directory)
                        self.assertIsInstance(dialog.layout().menuBar(), FileDialogTitleBar)
                        self.assertEqual(dialog.labelText(QFileDialog.DialogLabel.Accept), "Utwórz")
                        self.assertEqual(dialog.labelText(QFileDialog.DialogLabel.Reject), "Anuluj")
                        self.assertIn("QHeaderView::section", dialog.styleSheet())
                        self.assertEqual(dialog.proxyModel().headerData(0, Qt.Orientation.Horizontal), "Nazwa")
                        self.assertEqual(dialog.proxyModel().headerData(1, Qt.Orientation.Horizontal), "Rozmiar")
                        for name in ("backButton", "forwardButton", "toParentButton",
                                     "newFolderButton", "listModeButton", "detailModeButton"):
                            button = dialog.findChild(QToolButton, name)
                            self.assertIsNotNone(button, name)
                            self.assertFalse(button.icon().isNull(), name)
                            self.assertEqual(button.iconSize(), QSize(20, 20))
                        dialog.reject()
                    finally:
                        dialog.close()
                        dialog.deleteLater()
        finally:
            parent.close()

    def test_source_picker_retains_its_own_labels(self):
        dialog = create_directory_dialog(
            None, "dialog_select_title", "dialog_select_accept",
            theme_name="dark", translate=lambda key: SettingsLogic.tr(key, lang_code="pl"),
        )
        try:
            self.assertEqual(dialog.windowTitle(), "Wskaż folder do posortowania")
            self.assertEqual(dialog.labelText(QFileDialog.DialogLabel.Accept), "Wybierz")
        finally:
            dialog.close()

    def test_headers_and_navigation_use_selected_locale(self):
        for _, code, _ in SettingsLogic.get_languages():
            with self.subTest(locale=code):
                def tr(key, language=code):
                    return SettingsLogic.tr(key, lang_code=language)
                dialog = create_directory_dialog(None, "dialog_select_title", "dialog_select_accept",
                                                 theme_name="dark", translate=tr)
                try:
                    for col, key in enumerate(("qt_name", "qt_size", "qt_type", "qt_date_modified")):
                        self.assertEqual(dialog.proxyModel().headerData(col, Qt.Orientation.Horizontal), tr(key))
                    for name, key in (("backButton", "qt_back"), ("forwardButton", "qt_forward"),
                                      ("toParentButton", "qt_parent"), ("newFolderButton", "qt_new_folder"),
                                      ("listModeButton", "qt_list_view"), ("detailModeButton", "qt_detail_view")):
                        button = dialog.findChild(QToolButton, name)
                        self.assertIsNotNone(button)
                        self.assertEqual(button.toolTip(), tr(key))
                finally:
                    dialog.close()
                    dialog.deleteLater()
