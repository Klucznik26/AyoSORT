# SPDX-License-Identifier: GPL-3.0-only
# Copyright (C) 2026 Marek Zubrzycki (Klucznik MZ)
"""Qt Quick thumbnail fan with the existing QWidget renderer as fallback."""
import logging
import os

from PySide6.QtCore import Qt, QUrl
from PySide6.QtGui import QColor
from PySide6.QtWidgets import QStackedLayout, QWidget

from core.sort_settings_logic import SettingsLogic
from gui.sort_preview_widgets import PreviewFanWidget as PainterPreviewFanWidget

LOGGER = logging.getLogger(__name__)


class PreviewFanWidget(QWidget):
    """Preserve the preview API without moving sorting logic to QML."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.paths = []
        self.hub_compact = False
        self.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
        self._layout = QStackedLayout(self)
        self._layout.setContentsMargins(0, 0, 0, 0)
        self._fallback = PainterPreviewFanWidget(self)
        self._layout.addWidget(self._fallback)
        self._quick = None
        self._root = None
        if os.environ.get("AYOSORT_DISABLE_QTQUICK") != "1":
            self._init_quick()
        self.hide()

    def _init_quick(self):
        try:
            from PySide6.QtQuickWidgets import QQuickWidget
        except ImportError:
            LOGGER.warning("Qt Quick unavailable; using QWidget thumbnail fan")
            return

        quick = QQuickWidget(self)
        self._quick = quick
        quick.setClearColor(QColor(Qt.GlobalColor.transparent))
        quick.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
        quick.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        quick.setResizeMode(QQuickWidget.ResizeMode.SizeRootObjectToView)
        self._layout.addWidget(quick)
        quick.statusChanged.connect(self._on_quick_status)
        quick.sceneGraphError.connect(self._on_scene_error)
        quick.setSource(QUrl.fromLocalFile(str(
            SettingsLogic.base_dir() / "gui" / "qml" / "PreviewFan.qml"
        )))
        self._on_quick_status(quick.status())

    @property
    def quick_active(self):
        return self._root is not None

    def _on_quick_status(self, status):
        from PySide6.QtQuickWidgets import QQuickWidget

        if status == QQuickWidget.Status.Ready and self._quick is not None:
            self._root = self._quick.rootObject()
            if self._root is not None:
                self._apply_images()
                self._layout.setCurrentWidget(self._quick)
        elif status == QQuickWidget.Status.Error:
            errors = self._quick.errors() if self._quick is not None else []
            LOGGER.warning("Qt Quick fan unavailable: %s", "; ".join(e.toString() for e in errors))
            self._use_fallback()

    def _on_scene_error(self, _error, message):
        LOGGER.warning("Qt Quick scene graph: %s", message)
        self._use_fallback()

    def _use_fallback(self):
        self._root = None
        self._layout.setCurrentWidget(self._fallback)
        self._fallback.hub_compact = self.hub_compact
        self._fallback.set_images(self.paths)

    def _apply_images(self):
        if self._root is not None:
            self._root.setProperty("compact", self.hub_compact)
            urls = [QUrl.fromLocalFile(str(p)).toString() for p in self.paths]
            self._root.setProperty("imageUrls", urls)

    def set_images(self, image_paths):
        self.paths = list(image_paths[:5])
        if self._root is not None:
            self._apply_images()
        else:
            self._fallback.hub_compact = self.hub_compact
            self._fallback.set_images(self.paths)
        self.setVisible(len(self.paths) > 1)
