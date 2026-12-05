# SPDX-License-Identifier: GPL-3.0-only
# Copyright (C) 2026 Marek Zubrzycki (Klucznik MZ)
"""Independent settings dialog following AyoUP's settings-to-theme flow."""
from pathlib import Path

from PySide6.QtCore import Qt, QUrl
from PySide6.QtGui import QDesktopServices, QPalette
from PySide6.QtWidgets import QDialog, QFrame, QHBoxLayout, QLabel, QPushButton, QVBoxLayout, QWidget

from core.sort_settings_logic import SettingsLogic
from core.sort_theme_selector_logic import ThemeSelectorLogic
from gui.sort_dialog_title_ui import FileDialogTitleBar, _color


class SortPreferencesUI(QDialog):
    def __init__(self, parent=None, *, theme_action=None, translate=None, theme_provider=None,
                 destination_provider=None, destination_action=None):
        super().__init__(parent)
        self._tr = translate or SettingsLogic.tr
        self._theme_provider = theme_provider or ThemeSelectorLogic.get_theme
        self._theme_action = theme_action
        self._destination_provider = destination_provider
        self._destination_action = destination_action
        self._destination = None
        self._destination_fixed = False
        self._destination_available = False
        self._categories = []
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

        self.destination_panel = QFrame(self)
        self.destination_panel.setObjectName("destinationBanner")
        destination_layout = QVBoxLayout(self.destination_panel)
        destination_layout.setContentsMargins(9, 8, 9, 8)
        destination_layout.setSpacing(3)
        self.destination_title = QLabel()
        self.destination_title.setObjectName("destinationTitle")
        self.destination_title.setWordWrap(True)
        self.destination_path = QLabel()
        self.destination_path.setObjectName("destinationPath")
        self.destination_path.setWordWrap(True)
        self.destination_path.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        self.destination_mode = QLabel()
        self.destination_mode.setProperty("secondary", True)
        self.destination_mode.setWordWrap(True)
        self.btn_open_destination = QPushButton()
        self.btn_open_destination.clicked.connect(self._open_destination)
        destination_layout.addWidget(self.destination_title)
        destination_layout.addWidget(self.destination_path)
        destination_layout.addWidget(self.destination_mode)
        destination_layout.addWidget(self.btn_open_destination)
        layout.addWidget(self.destination_panel)

        self.btn_create_catalog = QPushButton()
        self.btn_create_catalog.setObjectName("runButton")
        self.btn_create_catalog.setText(self._tr("btn_create_catalog").replace("\n", " ") + "…")
        self.btn_create_catalog.setEnabled(destination_action is not None)
        self.btn_create_catalog.clicked.connect(self._choose_destination)
        layout.addWidget(self.btn_create_catalog)
        self._refresh_destination()

        layout.addStretch(1)
        buttons = QHBoxLayout()
        buttons.addStretch(1)
        self.close_button = QPushButton(self._tr("btn_close"))
        self.close_button.clicked.connect(self.accept)
        buttons.addWidget(self.close_button)
        layout.addLayout(buttons)
        self._refresh_theme()

    def _choose_destination(self):
        if self._destination_action is not None:
            self._destination_action(self)
            self._refresh_destination()

    def _refresh_destination(self):
        if self._destination_provider is not None:
            self.set_destination_info(*self._destination_provider())
        self.retranslate_destination()

    def retranslate_destination(self):
        self.destination_title.setText(self._tr("destination_title"))
        self.btn_open_destination.setText(self._tr("destination_open"))
        self._render_destination()

    def set_destination_info(self, path: str | None, fixed: bool, categories: list[str], available: bool):
        self._destination = path
        self._destination_fixed = fixed
        self._destination_available = available
        self._categories = categories
        self._render_destination()

    def _render_destination(self):
        if self._destination:
            self.destination_path.setText(self._destination)
            self.destination_path.setToolTip(self._destination)
            if self._destination_fixed and not self._destination_available:
                mode = self._tr("msg_error_access").format(e=self._destination)
            else:
                mode_key = "destination_fixed" if self._destination_fixed else "destination_source"
                mode = self._tr(mode_key)
            categories = " • ".join(self._categories)
            self.destination_mode.setText(f"{mode}\n{categories}" if categories else mode)
            self.btn_open_destination.setEnabled(self._destination_available and Path(self._destination).is_dir())
        else:
            self.destination_path.setText(self._tr("destination_pending"))
            self.destination_path.setToolTip("")
            self.destination_mode.setText(self._tr("destination_pending_hint"))
            self.btn_open_destination.setEnabled(False)

    def _open_destination(self):
        if self._destination and Path(self._destination).is_dir():
            QDesktopServices.openUrl(QUrl.fromLocalFile(self._destination))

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
