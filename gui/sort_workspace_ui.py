# SPDX-License-Identifier: GPL-3.0-only
# Copyright (C) 2026 Marek Zubrzycki (Klucznik MZ)
from PySide6.QtWidgets import QHBoxLayout, QWidget

from gui.sort_batch_ui import BatchUI
from gui.sort_file_drop_ui import FileDropUI
from gui.sort_preview_ui import PreviewUI
from gui.sort_settings_ui import SettingsUI


class SortWorkspaceUI(QWidget):
    def __init__(self, version: str, on_drop_callback=None, parent=None, *, preview_width=270):
        super().__init__(parent)
        self.settings_ui = SettingsUI(version, self)
        self.batch_ui = BatchUI(self)
        self.file_drop_ui = FileDropUI(on_drop_callback, self)
        self.preview_ui = PreviewUI(self)
        self.preview_ui.setFixedWidth(max(260, int(preview_width)))

        layout = QHBoxLayout(self)
        layout.setContentsMargins(10, 10, 10, 10)
        layout.setSpacing(10)
        layout.addWidget(self.settings_ui)
        layout.addWidget(self.batch_ui)
        layout.addWidget(self.file_drop_ui, 1)
        layout.addWidget(self.preview_ui, 0)

    def retranslate_ui(self):
        self.settings_ui.retranslate_ui()
        self.batch_ui.retranslate_ui()
        self.file_drop_ui.retranslate_ui()
        self.preview_ui.retranslate_ui()

    def set_destination_info(self, path: str | None, fixed: bool, categories: list[str], available: bool):
        self.settings_ui.set_destination_info(path, fixed, categories, available)
