# SPDX-License-Identifier: GPL-3.0-only
# Copyright (C) 2026 Marek Zubrzycki (Klucznik MZ)
from PySide6.QtCore import QEvent, QSize, Qt, QTimer, Signal
from PySide6.QtGui import QColor, QIcon, QPixmap
from PySide6.QtWidgets import QApplication, QFrame, QMessageBox, QPushButton, QVBoxLayout

from core.sort_icon_crop_logic import crop_alpha_pixmap
from core.sort_settings_logic import SettingsLogic
from gui.sort_silver_orbit_ui import install_silver_orbit
from gui.sort_steel_panel_ui import create_steel_background


class SettingsUI(QFrame):
    language_changed = Signal(str)
    theme_changed = Signal(str)
    close_requested = Signal()
    destination_requested = Signal(object)

    def __init__(self, version: str, parent=None):
        super().__init__(parent)
        self.version = version
        self._destination_info = (None, False, [], False)
        self.setObjectName("narrowPanel")
        self.setFixedWidth(60)
        self._steel_background = None
        self._steel_attempted = False
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 20, 0, 20)
        layout.setSpacing(20)
        self.btn_info = self._create_button()
        self.btn_info.clicked.connect(self.show_info_dialog)
        self.btn_language = self._create_button()
        self.btn_language.clicked.connect(self.show_language_dialog)
        self.btn_theme = self._create_button()
        self.btn_theme.clicked.connect(self.show_preferences_dialog)
        self.btn_close = self._create_button()
        self.btn_close.setProperty("danger", True)
        self.btn_close.clicked.connect(self.close_requested.emit)
        layout.addWidget(self.btn_info, 0, Qt.AlignmentFlag.AlignHCenter)
        layout.addStretch()
        layout.addWidget(self.btn_language, 0, Qt.AlignmentFlag.AlignHCenter)
        layout.addWidget(self.btn_theme, 0, Qt.AlignmentFlag.AlignHCenter)
        layout.addWidget(self.btn_close, 0, Qt.AlignmentFlag.AlignHCenter)
        self.retranslate_ui()
        QTimer.singleShot(0, self._load_icons)
        install_silver_orbit(QApplication.instance())

    def apply_theme(self, theme):
        color = QColor(theme.get("bg_main", ""))
        if not color.isValid():
            color = self.palette().color(self.backgroundRole())
        if not self._steel_attempted:
            self._steel_attempted = True
            view = create_steel_background(self, color)
            if view is not None:
                self._steel_background = view
                view.setGeometry(self.rect())
                view.lower()
                for button in (self.btn_info, self.btn_language, self.btn_theme, self.btn_close):
                    button.raise_()
                view.sceneGraphError.connect(self._steel_failed)
                view.rootObject().shaderFailedChanged.connect(self._check_steel)
                view.show()
                QTimer.singleShot(0, self._check_steel)
        if self._steel_background is not None:
            self._steel_background.setClearColor(color)

    def _check_steel(self):
        view = self._steel_background
        if view is not None and view.rootObject() is not None:
            if view.rootObject().property("shaderFailed"):
                self._steel_failed(view.rootObject().property("shaderLog"))

    def _steel_failed(self, *_details):
        view = self._steel_background
        if view is not None:
            self._steel_background = None
            view.hide()
            view.deleteLater()
            self.update()

    def resizeEvent(self, event):
        super().resizeEvent(event)
        if self._steel_background is not None:
            self._steel_background.setGeometry(self.rect())

    def _create_button(self, text: str = "") -> QPushButton:
        button = QPushButton(text)
        button.setObjectName("iconButton")
        button.setFixedSize(44, 44)
        button.setProperty("sortSidebarOrbit", True)
        button.installEventFilter(self)
        button.setCursor(Qt.CursorShape.PointingHandCursor)
        return button

    def eventFilter(self, obj, event):
        if event.type() in (QEvent.Type.Enter, QEvent.Type.Leave):
            hovered = event.type() == QEvent.Type.Enter
            if obj is self.btn_info:
                size = 43 if hovered else 39
            elif obj in (self.btn_language, self.btn_theme, self.btn_close):
                size = 35 if hovered else 32
            else:
                return super().eventFilter(obj, event)
            obj.setIconSize(QSize(size, size))
        return super().eventFilter(obj, event)

    def _load_icons(self):
        self._set_logo_icon(self.btn_info)
        self._set_icon(self.btn_language, "languages", "🌐\uFE0E")
        self._set_icon(self.btn_theme, "settings", "⚙")
        self._set_icon(self.btn_close, "exit", "⏻")

    def _set_icon(self, button: QPushButton, stem: str, fallback: str):
        directory = SettingsLogic.base_dir() / "assets" / "icons"
        svg = directory / f"{stem}_outline.svg"
        if svg.is_file():
            icon = QIcon(str(svg))
            if not icon.pixmap(QSize(32, 32)).isNull():
                button.setText("")
                button.setIcon(icon)
                button.setIconSize(QSize(32, 32))
                return

        pixmap = QPixmap(str(directory / f"{stem}.png"))
        if not pixmap.isNull():
            button.setText("")
            button.setIcon(QIcon(crop_alpha_pixmap(pixmap)))
            button.setIconSize(QSize(32, 32))
        else:
            button.setIcon(QIcon())
            button.setText(fallback)

    def _set_logo_icon(self, button: QPushButton):
        path = SettingsLogic.base_dir() / "assets" / "ASORT.png"
        if path.exists():
            pixmap = QPixmap(str(path))
            if not pixmap.isNull():
                button.setIcon(QIcon(crop_alpha_pixmap(pixmap)))
                button.setIconSize(QSize(39, 39))
                return
        button.setText("ⓘ")

    def retranslate_ui(self):
        self.btn_info.setToolTip(SettingsLogic.tr("info_title", "Info"))
        self.btn_language.setToolTip(SettingsLogic.tr("label_language", "Language"))
        self.btn_theme.setToolTip(SettingsLogic.tr("settings_title", "Settings"))
        self.btn_close.setToolTip(SettingsLogic.tr("btn_close", "Close"))

    def show_info_dialog(self):
        from gui.sort_settings_info_ui import SettingsInfoUI

        SettingsInfoUI(self.version, self.window().styleSheet(), self).exec()

    def show_language_dialog(self):
        from gui.sort_settings_language_ui import SettingsLanguageUI

        dialog = SettingsLanguageUI(self)
        dialog.language_selected.connect(self._apply_language)
        dialog.exec()

    def set_destination_info(self, path, fixed, categories, available):
        self._destination_info = (path, fixed, categories, available)

    def destination_info(self):
        return self._destination_info

    def show_preferences_dialog(self):
        from gui.sort_preferences_ui import SortPreferencesUI

        dialog = SortPreferencesUI(
            self, theme_action=self.show_theme_dialog,
            destination_provider=self.destination_info,
            destination_action=self.destination_requested.emit,
        )
        try:
            dialog.exec()
        finally:
            dialog.deleteLater()

    def show_theme_dialog(self, parent=None):
        from gui.sort_theme_selector_ui import ThemeSelectorUI

        dialog = ThemeSelectorUI(parent or self)
        dialog.setStyleSheet(self.window().styleSheet())
        dialog.theme_selected.connect(self._apply_theme)
        try:
            dialog.exec()
        finally:
            dialog.deleteLater()

    def _apply_language(self, code: str):
        try:
            SettingsLogic.set_language(code)
        except OSError as exc:
            QMessageBox.critical(self, SettingsLogic.tr("error_title", "Error"), str(exc))
            return
        self.language_changed.emit(code)

    def _apply_theme(self, code: str):
        try:
            SettingsLogic.set_theme(code)
        except OSError as exc:
            QMessageBox.critical(self, SettingsLogic.tr("error_title", "Error"), str(exc))
            return
        self.theme_changed.emit(code)
