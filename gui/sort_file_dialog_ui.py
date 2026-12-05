# SPDX-License-Identifier: GPL-3.0-only
# Copyright (C) 2026 Marek Zubrzycki (Klucznik MZ)
"""The AyoUP directory picker design, using AyoSORT's theme and translations."""
from PySide6.QtCore import QIdentityProxyModel, QSize, Qt
from PySide6.QtGui import QColor, QPalette
from PySide6.QtWidgets import QFileDialog, QToolButton

from core.sort_settings_logic import SettingsLogic
from core.sort_theme_selector_logic import ThemeSelectorLogic
from gui.sort_dialog_title_ui import FileDialogTitleBar, _color, _navigation_icon

_SHAPES = {
    "backButton": '<path d="M14.5 5.5 8 12l6.5 6.5"/>',
    "forwardButton": '<path d="m9.5 5.5 6.5 6.5-6.5 6.5"/>',
    "toParentButton": '<path d="M12 19V5m-6 6 6-6 6 6"/>',
    "newFolderButton": '<path d="M3 7V5h6l2 2h10v13H3V7Zm9 4v6m-3-3h6"/>',
    "listModeButton": '<path d="M9 6h12M9 12h12M9 18h12"/><path d="M3 6h1M3 12h1M3 18h1"/>',
    "detailModeButton": '<rect x="3" y="4" width="18" height="16" rx="2"/><path d="M3 9h18M3 14h18M10 9v11"/>',
}

_NAVIGATION_KEYS = {
    "backButton": "qt_back",
    "forwardButton": "qt_forward",
    "toParentButton": "qt_parent",
    "newFolderButton": "qt_new_folder",
    "listModeButton": "qt_list_view",
    "detailModeButton": "qt_detail_view",
}


class LocalizedDirectoryModel(QIdentityProxyModel):
    """Translate visible file-system headers without changing sort or paths."""
    _headers = ("qt_name", "qt_size", "qt_type", "qt_date_modified")

    def __init__(self, translate, parent=None):
        super().__init__(parent)
        self._translate = translate

    def headerData(self, section, orientation, role=Qt.ItemDataRole.DisplayRole):
        if (orientation == Qt.Orientation.Horizontal and role == Qt.ItemDataRole.DisplayRole
                and 0 <= section < len(self._headers)):
            return self._translate(self._headers[section])
        return super().headerData(section, orientation, role)


def create_directory_dialog(parent, title_key, accept_key, *, theme_name=None, translate=None):
    tr = translate or SettingsLogic.tr
    dialog = QFileDialog(parent)
    dialog.setOption(QFileDialog.Option.DontUseNativeDialog, True)
    dialog.setWindowTitle(tr(title_key))
    dialog.setFileMode(QFileDialog.FileMode.Directory)
    dialog.setAcceptMode(QFileDialog.AcceptMode.AcceptOpen)
    dialog.setOption(QFileDialog.Option.ShowDirsOnly, True)
    dialog.setModal(True)
    dialog._localized_model = LocalizedDirectoryModel(tr, dialog)
    dialog.setProxyModel(dialog._localized_model)
    for label, key in (
        (QFileDialog.DialogLabel.LookIn, "dialog_look_in"),
        (QFileDialog.DialogLabel.FileName, "dialog_file_name"),
        (QFileDialog.DialogLabel.FileType, "dialog_file_type"),
        (QFileDialog.DialogLabel.Accept, accept_key),
        (QFileDialog.DialogLabel.Reject, "btn_cancel"),
    ):
        dialog.setLabelText(label, tr(key))

    theme = ThemeSelectorLogic.get_theme(theme_name)
    dialog.setWindowFlag(Qt.WindowType.FramelessWindowHint, True)
    dialog.setObjectName("ayoFileDialog")
    # Keep header and file list readable in all SORT palettes, including System.
    dialog.setStyleSheet(
        ThemeSelectorLogic.get_stylesheet(theme["name"])
        + f"""
        QFileDialog#ayoFileDialog {{ background: {theme['bg_main']}; border: 1px solid {theme['border']}; }}
        QFileDialog QHeaderView::section {{ background: {theme['button_bg']};
            color: {theme.get('button_text', theme['text'])}; border: none;
            border-right: 1px solid {theme['border']}; border-bottom: 1px solid {theme['border']}; padding: 4px; }}
        QFileDialog QHeaderView {{ background: {theme['button_bg']}; }}
        QFileDialog QAbstractItemView::item:selected {{ background: {theme['selection_bg']}; color: {theme['selection_text']}; }}
        """
    )
    dialog.ensurePolished()
    palette = dialog.palette()
    theme = {**theme, "icon_color": theme.get("icon_color", theme["text"])}
    normal = _color(theme["icon_color"], palette, QPalette.ColorRole.WindowText)
    if theme["name"] == "emerald":
        normal = QColor("#B7BEC4")
    active = _color(theme["title"], palette, QPalette.ColorRole.WindowText)
    selected = _color(theme["selection_text"], palette, QPalette.ColorRole.HighlightedText)
    disabled = _color(theme["text_muted"], palette, QPalette.ColorRole.Mid)
    # Disabled controls remain visible, but distinctly dimmer than enabled ones.
    disabled = QColor.fromRgbF(
        0.65 * disabled.redF() + 0.35 * normal.redF(),
        0.65 * disabled.greenF() + 0.35 * normal.greenF(),
        0.65 * disabled.blueF() + 0.35 * normal.blueF(),
    )
    for name, shape in _SHAPES.items():
        button = dialog.findChild(QToolButton, name)
        if button is None:
            continue
        label = tr(_NAVIGATION_KEYS[name])
        button.setToolTip(label)
        button.setAccessibleName(label)
        button.setIcon(_navigation_icon(shape, normal, active, selected, disabled))
        button.setIconSize(QSize(20, 20))
        button.setMinimumSize(30, 30)
        button.setStyleSheet(
            "QToolButton { background: transparent; border: 1px solid transparent;"
            " border-radius: 5px; padding: 3px; }"
            f"QToolButton:hover:!disabled {{ background: {theme['field_alt_bg']};"
            f" border: 1px solid {theme['border']}; }}"
            f"QToolButton:checked, QToolButton:checked:hover {{ background: {theme['selection_bg']};"
            f" border: 1px solid {theme['selection_bg']}; }}"
            f"QToolButton:pressed:!checked {{ background: {theme['field_alt_bg']};"
            f" border: 1px solid {theme['accent']}; }}"
            "QToolButton:disabled { background: transparent; }"
        )
    dialog.layout().setMenuBar(FileDialogTitleBar(
        dialog, theme, normal, active, selected, disabled,
        translate=lambda key: tr("btn_cancel" if key == "qt_cancel" else key),
    ))
    dialog.setSizeGripEnabled(True)
    return dialog
