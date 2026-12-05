# SPDX-License-Identifier: GPL-3.0-only
# Copyright (C) 2026 Marek Zubrzycki (Klucznik MZ)
from core.sort_settings_logic import SettingsLogic
from core.sort_theme_selector_theme_arctic import THEME as ARCTIC_THEME
from core.sort_theme_selector_theme_creative import THEME as CREATIVE_THEME
from core.sort_theme_selector_theme_dark import THEME as DARK_THEME
from core.sort_theme_selector_theme_emerald import THEME as EMERALD_THEME
from core.sort_theme_selector_theme_light import THEME as LIGHT_THEME
from core.sort_theme_selector_theme_relax import THEME as RELAX_THEME
from core.sort_theme_selector_theme_system import THEME as SYSTEM_THEME

_THEME_MAP = {
    "emerald": EMERALD_THEME,
    "dark": DARK_THEME,
    "light": LIGHT_THEME,
    "creative": CREATIVE_THEME,
    "relax": RELAX_THEME,
    "arctic": ARCTIC_THEME,
    "system": SYSTEM_THEME,
}


class ThemeSelectorLogic:
    @staticmethod
    def get_theme_codes() -> list[str]:
        return SettingsLogic.get_theme_codes()

    @staticmethod
    def get_theme(theme_name: str | None = None) -> dict:
        return _THEME_MAP.get(theme_name or SettingsLogic.get_theme(), EMERALD_THEME)

    @staticmethod
    def get_stylesheet(theme_name: str | None = None) -> str:
        t = ThemeSelectorLogic.get_theme(theme_name)
        header_text = t['button_text']
        return f"""
        QWidget {{ color: {t['text']}; font-size: 11px; }}
        QWidget#main_widget, QMainWindow {{ background-color: {t['bg_main']}; }}
        QDialog {{ background-color: {t['bg_main']}; color: {t['text']}; }}
        QFrame#leftPanel, QFrame#rightPanel {{ background: {t['panel_bg']}; border: 1px solid {t['panel_border']}; border-radius: 14px; }}
        QFrame#narrowPanel {{ background: {t['narrow_bg']}; border: 1px solid {t['narrow_border']}; border-radius: 14px; }}
        QFrame#destinationBanner {{ background: {t['field_bg']}; border: 1px solid {t['accent']}; border-radius: 12px; }}
        QLabel#destinationTitle {{ color: {t['text']}; font-weight: bold; font-size: 12px; }}
        QLabel#destinationPath {{ color: {t['text']}; font-weight: bold; font-size: 13px; }}
        QToolButton:disabled {{ color: {t['text_muted']}; background: transparent; }}
        QFrame#glassPanel {{ background: {t['panel_bg']}; border: 1px solid {t['panel_border']}; border-radius: 12px; }}
        QFrame#startupPanel {{ background: {t['panel_bg']}; border-radius: 18px; border: 1px solid {t['panel_border']}; }}
        QLabel {{ color: {t['text']}; }}
        QLabel[secondary='true'] {{ color: {t['text_muted']}; }}
        QLabel#dropArea {{ background: transparent; color: {t['text_muted']}; font-size: 18px; border: none; border-radius: 10px; padding: 15px; }}
        QLabel#fileCountLabel {{ background-color: {t['corner_bg']}; color: {t['text']}; border: 1px solid {t['border']}; border-radius: 8px; padding: 4px 8px; }}
        QLabel#startupTitle {{ color: {t['title']}; font-size: 34px; font-weight: 700; letter-spacing: 1px; }}
        QLabel#startupStatus {{ color: {t['text_muted']}; font-size: 15px; }}
        QPushButton {{ background-color: {t['button_bg']}; color: {t['button_text']}; border: 1px solid {t['border']}; border-radius: 8px; padding: 8px 12px; }}
        QPushButton:hover {{ background-color: {t['button_hover']}; border: 1px solid {t['accent']}; color: {t['button_hover_text']}; }}
        QPushButton:pressed {{ background-color: {t['button_pressed']}; color: {t['button_pressed_text']}; }}
        QPushButton:disabled {{ background-color: {t['button_disabled_bg']}; color: {t['button_disabled_text']}; border: 1px solid {t['panel_border']}; }}
        QPushButton#runButton {{ background-color: {t['run_btn_bg']}; color: {t['run_btn_color']}; border: {t['run_btn_border']}; font-weight: bold; }}
        QPushButton#runButton:hover {{ background-color: {t['run_btn_hover_bg']}; color: {t['run_btn_hover_color']}; border: {t['run_btn_hover_border']}; }}
        QPushButton#runButton:pressed {{ background-color: {t['run_btn_pressed_bg']}; color: {t['button_pressed_text']}; }}
        QPushButton#runButton[batchState="running"] {{ background-color: #923A45; color: #FFFFFF; border: 1px solid #D76D7B; }}
        QPushButton#runButton[batchState="running"]:hover {{ background-color: #AA4653; color: #FFFFFF; border: 1px solid #F7A4AE; }}
        QPushButton#runButton[batchState="running"]:pressed {{ background-color: #73313B; color: #FFFFFF; }}
        QPushButton#runButton[batchState="stopping"]:disabled {{ background-color: #5B4C35; color: #FFE0AF; border: 1px solid #A88A55; }}
        QPushButton#iconButton {{ background-color: transparent; border: none; color: {t['icon_color']}; font-size: 24px; border-radius: 10px; padding: 0; }}
        QPushButton#iconButton:hover {{ background-color: {t['hover']}; color: {t['title']}; }}
        QPushButton#iconButton[danger='true'] {{ color: {t['danger']}; }}
        QPushButton#iconButton[danger='true']:hover {{ background-color: {t['danger_hover']}; color: {t['danger']}; }}
        QToolButton {{ background-color: transparent; border: none; border-radius: 4px; color: {t['icon_color']}; padding: 4px; }}
        QToolButton:hover {{ background-color: {t['hover']}; color: {t['title']}; }}
        QToolButton:pressed {{ background-color: {t['selection_bg']}; color: {t['selection_text']}; }}
        QComboBox, QLineEdit {{ background-color: {t['field_bg']}; color: {t['text']}; border: 1px solid {t['border']}; border-radius: 8px; padding: 4px 6px; }}
        QComboBox::drop-down {{ border: none; }}
        QComboBox#sortModeSelector {{ background: {t['field_alt_bg']}; border: 1px solid {t['border']}; border-radius: 8px; padding: 6px 24px 6px 9px; combobox-popup: 0; }}
        QComboBox#sortModeSelector:hover, QComboBox#sortModeSelector:on {{ border: 1px solid {t['accent']}; }}
        QListView#sortModePopupView {{ background: {t['field_alt_bg']}; border: none; outline: none; padding: 0; }}
        QComboBox#sortModeSelector::drop-down {{ width: 23px; border: none; }}
        QComboBox#sortModeSelector:disabled {{ color: {t['text_muted']}; }}
        QComboBox#openSourceSelector {{
            background-color: {t['field_alt_bg']}; color: {t['text']};
            border: 1px solid {t['border']}; border-radius: 8px;
            padding: 8px 25px 8px 9px; font-size: 11px; font-weight: bold;
        }}
        QComboBox#openSourceSelector:hover, QComboBox#openSourceSelector:on {{
            border: 1px solid {t['accent']};
        }}
        QComboBox#openSourceSelector::drop-down {{ width: 23px; border: none; }}
        QComboBox#openSourceSelector QAbstractItemView {{
            background-color: {t['field_alt_bg']}; color: {t['text']};
            border: 1px solid {t['border']}; border-radius: 4px; outline: none;
            selection-background-color: {t['selection_bg']};
            selection-color: {t['selection_text']};
        }}
        QComboBox#openSourceSelector QAbstractItemView::item {{
            min-height: 34px; padding: 5px 8px;
        }}
        QComboBox#openSourceSelector QAbstractItemView::item:hover,
        QComboBox#openSourceSelector QAbstractItemView::item:selected,
        QComboBox#openSourceSelector QAbstractItemView::item:selected:hover {{
            background-color: {t['selection_bg']}; color: {t['selection_text']};
        }}
        QMenu {{
            background-color: {t['field_alt_bg']}; color: {t['text']};
            border: 1px solid {t['border']}; padding: 3px;
        }}
        QMenu::item {{ padding: 7px 14px; }}
        QMenu::item:selected {{ background-color: {t['selection_bg']}; color: {t['selection_text']}; }}

        QComboBox QAbstractItemView, QListWidget, QListView, QTreeView, QTableView, QTableWidget {{
            background-color: {t['field_alt_bg']};
            color: {t['text']};
            border: 1px solid {t['border']};
            outline: none;
            selection-background-color: {t['selection_bg']};
            selection-color: {t['selection_text']};
            border-radius: 6px;
        }}
        QListWidget::item:hover, QListView::item:hover, QTreeView::item:hover, QTableView::item:hover, QTableWidget::item:hover {{ background-color: {t['button_hover']}; color: {t['button_hover_text']}; }}
        QListWidget::item:selected, QListView::item:selected, QTreeView::item:selected, QTableView::item:selected, QTableWidget::item:selected,
        QListWidget::item:selected:hover, QListView::item:selected:hover, QTreeView::item:selected:hover, QTableView::item:selected:hover, QTableWidget::item:selected:hover {{
            background-color: {t['selection_bg']}; color: {t['selection_text']};
        }}
        QHeaderView::section {{ background-color: {t['button_bg']}; color: {header_text}; border: none; border-right: 1px solid {t['border']}; border-bottom: 1px solid {t['border']}; padding: 4px; }}
        QScrollBar:vertical {{ background: {t['field_alt_bg']}; width: 12px; margin: 2px; border: 1px solid {t['border']}; border-radius: 6px; }}
        QScrollBar::handle:vertical {{ background: {t['scrollbar_handle']}; min-height: 24px; border-radius: 6px; }}
        QScrollBar::handle:vertical:hover {{ background: {t['scrollbar_handle_hover']}; }}
        QScrollBar:horizontal {{ background: {t['field_alt_bg']}; height: 12px; margin: 2px; border: 1px solid {t['border']}; border-radius: 6px; }}
        QScrollBar::handle:horizontal {{ background: {t['scrollbar_handle']}; min-width: 24px; border-radius: 6px; }}
        QScrollBar::handle:horizontal:hover {{ background: {t['scrollbar_handle_hover']}; }}
        QScrollBar::add-line, QScrollBar::sub-line, QScrollBar::add-page, QScrollBar::sub-page {{ background: transparent; border: none; }}
        QProgressBar {{ background-color: {t['field_bg']}; border: 1px solid {t['border']}; border-radius: 6px; text-align: center; color: {t['text']}; }}
        QProgressBar::chunk {{ background-color: {t['accent']}; border-radius: 5px; }}
        QSlider::groove:horizontal {{ height: 6px; background: {t['field_bg']}; border-radius: 3px; }}
        QSlider::handle:horizontal {{ background: {t['accent']}; width: 16px; margin: -5px 0; border-radius: 8px; }}
        QSlider::sub-page:horizontal {{ background: {t['button_hover']}; border-radius: 3px; }}
        QSlider::add-page:horizontal {{ background: {t['field_bg']}; border-radius: 3px; }}
        """
