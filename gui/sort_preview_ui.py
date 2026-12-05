# SPDX-License-Identifier: GPL-3.0-only
# Copyright (C) 2026 Marek Zubrzycki (Klucznik MZ)
import json

from PySide6.QtCore import QSignalBlocker, Qt, Signal
from PySide6.QtWidgets import QFrame, QLabel, QSizePolicy, QVBoxLayout

from core.sort_settings_logic import SettingsLogic
from gui.sort_file_cards_ui import FileCardList
from gui.sort_quick_preview_ui import PreviewFanWidget
from gui.sort_signature_ui import SignatureUI


class PreviewUI(QFrame):
    sort_requested = Signal()
    selection_requested = Signal(int)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("rightPanel")
        self.setMinimumWidth(260)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        self.paths = []
        self._sort_mode = ("name", False)
        self._completed = False
        path = SettingsLogic.base_dir() / "assets" / "ayo_queue_order_names.json"
        self._order_names = json.loads(path.read_text(encoding="utf-8"))
        layout = QVBoxLayout(self)
        layout.setContentsMargins(10, 10, 10, 10)
        layout.setSpacing(10)
        self.top_glass = self._create_glass(layout, 0)
        self.top_glass.setMinimumHeight(155)
        self.top_glass.setMaximumHeight(205)
        self.mid_glass = self._create_glass(layout, 1)
        self.bottom_glass = SignatureUI(self)
        layout.addWidget(self.bottom_glass, 0)
        self.image_fan = PreviewFanWidget(self.top_glass)
        self.image_fan.hide()
        self.image_fan.sort_requested.connect(self.sort_requested.emit)
        self.image_fan.step_requested.connect(self._step)
        fan_policy = QSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Expanding)
        fan_policy.setRetainSizeWhenHidden(True)
        self.image_fan.setSizePolicy(fan_policy)
        self.file_count_label = QLabel("")
        self.file_count_label.setObjectName("fileCountLabel")
        self.file_count_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.file_count_label.hide()
        self.sort_label = QLabel()
        self.sort_label.setProperty("secondary", True)
        self.sort_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.sort_label.hide()
        self.top_glass.layout().addWidget(self.image_fan)
        self.top_glass.layout().addWidget(self.file_count_label, 0, Qt.AlignmentFlag.AlignCenter)
        self.top_glass.layout().addWidget(self.sort_label, 0, Qt.AlignmentFlag.AlignCenter)
        self.file_list = FileCardList(self.mid_glass)
        self.file_list.setObjectName("fileList")
        self.file_list.currentRowChanged.connect(self._selected)
        self.mid_glass.layout().addWidget(self.file_list)

    def _create_glass(self, parent_layout, stretch):
        frame = QFrame(objectName="glassPanel")
        layout = QVBoxLayout(frame)
        layout.setContentsMargins(8, 8, 8, 8)
        parent_layout.addWidget(frame, stretch)
        return frame

    def _selected(self, row):
        if 0 <= row < len(self.paths):
            self.image_fan.set_current(row)
            self.selection_requested.emit(row)

    def _step(self, delta):
        if self.paths:
            self.file_list.setCurrentRow(max(0, min(len(self.paths) - 1, self.file_list.currentRow() + delta)))

    def selected_path(self):
        row = self.file_list.currentRow()
        return self.paths[row] if 0 <= row < len(self.paths) else None

    def retranslate_ui(self):
        if self._completed:
            self.file_count_label.setText(SettingsLogic.tr("window_title_end"))
        elif len(self.paths) > 1:
            self.file_count_label.setText(SettingsLogic.tr("label_file_count").format(count=len(self.paths)))
            mode, descending = self._sort_mode
            labels = self._order_names.get(SettingsLogic.get_language(), self._order_names["en"])
            self.sort_label.setText(labels[mode] + (" ↓" if descending else " ↑"))

    def update_files(self, paths, current=0, sort_mode=("name", False), shuffle=False):
        self.paths = list(paths)
        self._sort_mode = sort_mode
        self._completed = False
        current = max(0, min(current, len(self.paths) - 1))
        self.image_fan.set_images(self.paths, current, shuffle)
        with QSignalBlocker(self.file_list):
            self.file_list.set_paths(self.paths, shuffle)
            if self.paths:
                self.file_list.setCurrentRow(current)
        visible = len(self.paths) > 1
        self.image_fan.setVisible(visible)
        self.file_count_label.setVisible(visible)
        self.sort_label.setVisible(visible)
        self.retranslate_ui()

    def clear_files(self, completed=False):
        self.update_files([])
        self._completed = completed
        self.file_count_label.setVisible(completed)
        self.retranslate_ui()
