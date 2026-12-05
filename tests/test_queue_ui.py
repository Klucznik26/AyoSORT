# SPDX-License-Identifier: GPL-3.0-only
# Copyright (C) 2026 Marek Zubrzycki (Klucznik MZ)
import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from PySide6.QtGui import QImage
from PySide6.QtWidgets import QApplication

from core.sort_settings_logic import SettingsLogic
from gui.sort_file_cards_ui import PATH_ROLE, FileCardList
from gui.sort_preview_ui import PreviewUI

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")


class QueueUiTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])

    def test_order_names_for_all_locales(self):
        path = SettingsLogic.base_dir() / "assets" / "ayo_queue_order_names.json"
        names = json.loads(path.read_text(encoding="utf-8"))
        self.assertEqual(set(names), {code for _, code, _ in SettingsLogic.get_languages()})
        for strings in names.values():
            self.assertEqual(set(strings), {"name", "size", "modified", "resolution"})
            self.assertTrue(all(strings.values()))

    def test_list_fan_and_selection_stay_synchronized(self):
        with patch.dict(os.environ, {"AYOSORT_DISABLE_QTQUICK": "1"}), tempfile.TemporaryDirectory() as tmp:
            image = QImage(20, 30, QImage.Format.Format_RGB32)
            image.fill(0xFF123456)
            paths = [str(Path(tmp) / f"{index}.png") for index in range(8)]
            for path in paths:
                self.assertTrue(image.save(path))
            panel = PreviewUI()
            try:
                selected = []
                cycles = []
                panel.selection_requested.connect(selected.append)
                panel.sort_requested.connect(lambda: cycles.append(True))
                panel.update_files(paths, 2)
                self.assertIsInstance(panel.file_list, FileCardList)
                self.assertEqual(panel.file_list.count(), 8)
                self.assertEqual(panel.file_list.item(2).data(PATH_ROLE), paths[2])
                self.assertEqual(panel.selected_path(), paths[2])
                self.assertEqual(selected, [])
                panel.image_fan.step_requested.emit(1)
                self.assertEqual(panel.selected_path(), paths[3])
                self.assertEqual(selected, [3])
                self.assertEqual(panel.image_fan._current, 3)
                panel.file_list.setCurrentRow(7)
                self.assertEqual(panel.image_fan._current, 7)
                panel.image_fan.step_requested.emit(1)
                self.assertEqual(panel.selected_path(), paths[7])
                panel.image_fan.sort_requested.emit()
                self.assertEqual(cycles, [True])
                panel.update_files(list(reversed(paths)), 0, ("size", True), True)
                self.assertEqual(panel.selected_path(), paths[7])
                self.assertTrue(panel.sort_label.text().endswith("↓"))
                panel.resize(270, 660)
                panel.show()
                self.app.processEvents()
                self.assertFalse(panel.grab().isNull())
                panel.clear_files()
                self.assertEqual(panel.file_list.count(), 0)
                self.assertTrue(panel.image_fan.isHidden())
            finally:
                panel.close()
