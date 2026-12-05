# SPDX-License-Identifier: GPL-3.0-only
# Copyright (C) 2026 Marek Zubrzycki (Klucznik MZ)
from math import pi, sin
from pathlib import Path

from PySide6.QtCore import QEasingCurve, QRect, QRectF, QSignalBlocker, QSize, Qt, QVariantAnimation, Signal
from PySide6.QtGui import QColor, QPainter, QPixmap
from PySide6.QtWidgets import QAbstractButton, QComboBox, QFrame, QHBoxLayout, QPushButton, QVBoxLayout

from core.sort_automatic_logic import AUTO_MODES
from core.sort_icon_crop_logic import crop_alpha_pixmap
from core.sort_settings_logic import SettingsLogic
from gui.sort_mode_selector_ui import SortModeSelector


class SortIconButton(QAbstractButton):
    def __init__(self, pixmap: QPixmap, accent_color: str, parent=None):
        super().__init__(parent)
        self._icon_size = QSize(52, 52)
        self._pixmap = self._prepare_pixmap(pixmap)
        self._accent = QColor(accent_color)
        self._angle = 0.0
        self._scale = 1.0
        self._glow = 0.0
        self._spin = QVariantAnimation(self)
        self._spin.setStartValue(0.0)
        self._spin.setEndValue(1.0)
        self._spin.setDuration(340)
        self._spin.setEasingCurve(QEasingCurve.Type.OutCubic)
        self._spin.valueChanged.connect(self._update_animation)
        self.clicked.connect(self._play_spin)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.setFixedSize(56, 56)
        self.setProperty("sortCircularOrbit", True)

    def _prepare_pixmap(self, pixmap: QPixmap) -> QPixmap:
        if pixmap.isNull():
            return QPixmap()
        cropped = crop_alpha_pixmap(pixmap)
        if cropped.isNull():
            return QPixmap()
        return cropped.scaled(
            self._icon_size,
            Qt.AspectRatioMode.KeepAspectRatio,
            Qt.TransformationMode.SmoothTransformation,
        )

    def _update_animation(self, value):
        progress = float(value)
        self._angle = 360.0 * progress
        self._scale = 1.0 + (0.16 * sin(pi * progress))
        self._glow = sin(pi * progress)
        self.update()

    def _play_spin(self):
        if not self.isEnabled() or self._pixmap.isNull():
            return
        self._spin.stop()
        self._spin.setStartValue(0.0)
        self._spin.setEndValue(1.0)
        self._spin.start()

    def orbit_outline(self):
        # Follow the circular category badge rather than its square hit area.
        side = min(self.width(), self.height()) - 8.0
        return QRectF((self.width() - side) / 2, (self.height() - side) / 2, side, side)

    def sizeHint(self) -> QSize:
        return QSize(56, 56)

    def paintEvent(self, _event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform, True)

        hover_strength = 0.22 if self.underMouse() else 0.0
        glow_strength = max(hover_strength, self._glow)
        if glow_strength > 0:
            glow_color = QColor(self._accent)
            glow_color.setAlphaF(min(0.38, 0.10 + (0.22 * glow_strength)))
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(glow_color)
            painter.drawRoundedRect(self.rect().adjusted(3, 3, -3, -3), 12, 12)

        if self._pixmap.isNull():
            return

        if not self.isEnabled():
            painter.setOpacity(0.35)
        elif self.isDown():
            painter.setOpacity(0.82)

        center = self.rect().center()
        painter.translate(center)
        painter.rotate(self._angle)
        painter.scale(self._scale, self._scale)
        target = QRect(0, 0, self._pixmap.width(), self._pixmap.height())
        target.moveCenter(QRect(self.rect()).translated(-center).center())
        painter.drawPixmap(target, self._pixmap)


class BatchUI(QFrame):
    select_folder_requested = Signal()
    category_names_requested = Signal()
    sort_requested = Signal(str)
    undo_requested = Signal()
    automatic_requested = Signal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("leftPanel")
        self.setFixedWidth(200)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(10, 15, 10, 10)
        layout.setSpacing(8)

        self.btn_select_folder = QPushButton()
        self.btn_select_folder.setObjectName("runButton")
        self.btn_select_folder.setMinimumHeight(60)
        self.btn_select_folder.clicked.connect(self.select_folder_requested.emit)

        self.btn_category_names = QPushButton()
        self.btn_category_names.setObjectName("runButton")
        self.btn_category_names.setMinimumHeight(60)
        self.btn_category_names.clicked.connect(self.category_names_requested.emit)

        self.btn_undo = QPushButton()
        self.btn_undo.setObjectName("runButton")
        self.btn_undo.setMinimumHeight(44)
        self.btn_undo.clicked.connect(self.undo_requested.emit)

        layout.addWidget(self.btn_select_folder)
        layout.addWidget(self.btn_category_names)

        sort_layout = QHBoxLayout()
        sort_layout.setSpacing(6)
        sort_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.btn_good = self._create_sort_button("excellent.png", "good", "#4CAF50")
        self.btn_mid = self._create_sort_button("good.png", "mid", "#2196F3")
        self.btn_bad = self._create_sort_button("poor.png", "bad", "#F44336")
        for button in (self.btn_good, self.btn_mid, self.btn_bad):
            sort_layout.addWidget(button)
        layout.addLayout(sort_layout)

        # Independent automatic classification, never triggered by selection alone.
        self.sort_mode_selector = SortModeSelector(self)
        self.sort_mode_selector.setObjectName("sortModeSelector")
        self.sort_mode_selector.setMinimumHeight(36)
        self.sort_mode_selector.setSizeAdjustPolicy(QComboBox.SizeAdjustPolicy.AdjustToMinimumContentsLengthWithIcon)
        self.sort_mode_selector.setMinimumContentsLength(8)
        self.sort_mode_selector.setEnabled(False)
        layout.addWidget(self.sort_mode_selector)

        self.btn_sort = QPushButton(self)
        self.btn_sort.setObjectName("runButton")
        self.btn_sort.setMinimumHeight(44)
        self.btn_sort.setEnabled(False)
        self.btn_sort.clicked.connect(self._request_automatic)
        layout.addWidget(self.btn_sort)

        layout.addStretch(1)
        layout.addWidget(self.btn_undo)
        self.retranslate_ui()
        self.set_sort_enabled(False)
        self.set_automatic_enabled(False)

    def _request_automatic(self):
        mode = self.sort_mode_selector.currentData()
        if self.btn_sort.isEnabled() and mode in AUTO_MODES:
            self.automatic_requested.emit(mode)

    def set_automatic_enabled(self, enabled: bool):
        self.sort_mode_selector.setEnabled(enabled)
        self.btn_sort.setEnabled(enabled)

    def _create_sort_button(self, icon_filename: str, code: str, accent_color: str) -> SortIconButton:
        icon_path = Path(__file__).resolve().parent.parent / "assets" / "icons" / icon_filename
        pixmap = QPixmap(str(icon_path)) if icon_path.exists() else QPixmap()
        button = SortIconButton(pixmap, accent_color, self)
        button.clicked.connect(lambda _checked=False, key=code: self.sort_requested.emit(key))
        return button

    def retranslate_ui(self):
        category_names = SettingsLogic.get_category_display_names()
        self.btn_select_folder.setText(SettingsLogic.tr("btn_select_folder"))
        self.btn_category_names.setText(SettingsLogic.tr("btn_category_names", "Kategorie\nsortowania"))
        self.btn_undo.setText(SettingsLogic.tr("btn_undo", "Undo"))
        self.btn_sort.setText(SettingsLogic.tr("btn_sort", "Sort"))
        previous = self.sort_mode_selector.currentData()
        with QSignalBlocker(self.sort_mode_selector):
            self.sort_mode_selector.clear()
            for mode in AUTO_MODES:
                self.sort_mode_selector.addItem(SettingsLogic.tr("auto_" + mode), mode)
            self.sort_mode_selector.setCurrentIndex(max(0, self.sort_mode_selector.findData(previous)))
        self.btn_good.setToolTip(category_names["good"])
        self.btn_mid.setToolTip(category_names["mid"])
        self.btn_bad.setToolTip(category_names["bad"])

    def set_source_ready(self, ready: bool):
        self.set_sort_enabled(ready)

    def set_sort_enabled(self, enabled: bool):
        for button in (self.btn_good, self.btn_mid, self.btn_bad):
            button.setEnabled(enabled)

    def set_undo_enabled(self, enabled: bool):
        self.btn_undo.setEnabled(enabled)

    def set_busy(self, busy: bool):
        self.btn_select_folder.setEnabled(not busy)
        self.btn_category_names.setEnabled(not busy)
        if busy:
            self.set_sort_enabled(False)
            self.set_automatic_enabled(False)
            self.set_undo_enabled(False)
