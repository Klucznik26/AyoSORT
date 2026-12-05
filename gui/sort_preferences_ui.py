# SPDX-License-Identifier: GPL-3.0-only
# Copyright (C) 2026 Marek Zubrzycki (Klucznik MZ)
"""Independent settings dialog following AyoUP's settings-to-theme flow."""
from PySide6.QtCore import Qt
from PySide6.QtGui import QPalette
from PySide6.QtWidgets import QDialog, QHBoxLayout, QPushButton, QVBoxLayout, QWidget

from core.sort_settings_logic import SettingsLogic
from core.sort_theme_selector_logic import ThemeSelectorLogic
from gui.sort_dialog_title_ui import FileDialogTitleBar, _color


class SortPreferencesUI(QDialog):
    def __init__(self, parent=None, *, theme_action=None, translate=None, theme_provider=None):
        super().__init__(parent)
        self._tr = translate or SettingsLogic.tr
        self._theme_provider = theme_provider or ThemeSelectorLogic.get_theme
        self._theme_action = theme_action
        self.setModal(True)
        self.setWindowFlags(Qt.WindowType.Dialog | Qt.WindowType.FramelessWindowHint)
        self.setWindowTitle(self._tr("settings_title"))
        self.setObjectName("ayoPreferencesDialog")
        self.setMinimumWidth(490)
        self._outer = QVBoxLayout(self)
        self._outer.setContentsMargins(1, 1, 1, 1)
        self._outer.setSpacing(0)
        self._titlebar = None
        panel = QWidget(self)
        self._outer.addWidget(panel)
        layout = QVBoxLayout(panel)
        layout.setContentsMargins(18, 16, 18, 16)
        layout.setSpacing(12)

        self.theme_button = QPushButton()
        self.theme_button.clicked.connect(self._choose_theme)
        self.theme_button.setEnabled(theme_action is not None)
        layout.addWidget(self.theme_button)

        # Reserved space for future SORT-specific preferences; no dummy controls.
        layout.addStretch(1)
        buttons = QHBoxLayout()
        buttons.addStretch(1)
        self.close_button = QPushButton(self._tr("btn_close"))
        self.close_button.clicked.connect(self.accept)
        buttons.addWidget(self.close_button)
        layout.addLayout(buttons)
        self._refresh_theme()

    def _choose_theme(self):
        if self._theme_action is not None:
            self._theme_action(self)
            self._refresh_theme()

    def _refresh_theme(self):
        theme = self._theme_provider()
        palette = self.palette()
        role = QPalette.ColorRole
        self.setStyleSheet(
            ThemeSelectorLogic.get_stylesheet(theme["name"])
            + f"QDialog#ayoPreferencesDialog {{ background: {theme['bg_main']};"
            f" border: 1px solid {theme['border']}; }}"
        )
        if self._titlebar is not None:
            self._outer.removeWidget(self._titlebar)
            self._titlebar.hide()
            self._titlebar.deleteLater()
        self._titlebar = FileDialogTitleBar(
            self, theme,
            _color(theme.get("icon_color", theme["text"]), palette, role.WindowText),
            _color(theme["title"], palette, role.WindowText),
            _color(theme["selection_text"], palette, role.HighlightedText),
            _color(theme["text_muted"], palette, role.Mid),
            emblem_shape='<circle cx="12" cy="12" r="3"/><path d="M12 2v3M12 19v3M2 12h3M19 12h3M5 5l2 2M17 17l2 2M5 19l2-2M17 7l2-2"/>',
            translate=lambda key: self._tr("btn_close" if key == "qt_cancel" else key),
        )
        self._outer.insertWidget(0, self._titlebar)
        self.theme_button.setText(self._tr("select_theme_title").rstrip(":…") + "…")
