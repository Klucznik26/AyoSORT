# SPDX-License-Identifier: GPL-3.0-only
# Copyright (C) 2026 Marek Zubrzycki (Klucznik MZ)
"""Optional hardware-rendered heat-tinted steel background."""
import logging
import os
import shutil
import subprocess
import tempfile
from pathlib import Path

from PySide6.QtCore import Qt, QUrl
from PySide6.QtGui import QColor
from PySide6.QtWidgets import QApplication

from core.sort_settings_logic import SettingsLogic

LOGGER = logging.getLogger(__name__)


def create_steel_background(panel, clear_color: QColor):
    if (os.environ.get("AYOSORT_DISABLE_QTQUICK") == "1"
            or os.environ.get("AYOSORT_STEEL", "1") == "0"
            or QApplication.platformName() in ("offscreen", "minimal")
            or any(os.environ.get(key, "").lower() == "software"
                   for key in ("QT_QUICK_BACKEND", "QSG_RHI_BACKEND"))):
        return None

    view = None
    temporary = None
    try:
        from PySide6.QtQuickWidgets import QQuickWidget

        directory = SettingsLogic.base_dir() / "gui" / "qml"
        shader = directory / "heat_steel.frag.qsb"
        if not shader.is_file():
            qsb = shutil.which("pyside6-qsb") or shutil.which("qsb")
            if qsb is None:
                qsb = next((str(path) for path in (
                    Path("/usr/lib64/qt6/bin/qsb"), Path("/usr/lib/qt6/bin/qsb")
                ) if path.is_file() and os.access(path, os.X_OK)), None)
            if qsb is None:
                raise RuntimeError("qsb not found")
            temporary = tempfile.TemporaryDirectory(prefix="ayosort-steel-")
            shader = Path(temporary.name) / "heat_steel.frag.qsb"
            subprocess.run(  # noqa: S603
                [qsb, "--glsl", "300 es,330", "--hlsl", "50", "--msl", "12",
                 "-o", str(shader), str(directory / "heat_steel.frag")],
                check=True, capture_output=True, text=True, timeout=30,
            )
        view = QQuickWidget(panel)
        view.setObjectName("steelBackground")
        view.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        view.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
        view.setResizeMode(QQuickWidget.ResizeMode.SizeRootObjectToView)
        view.setClearColor(clear_color)
        # Exact defaults of the AyoUP material lab's heat-tinted steel (mode 6).
        view.setInitialProperties({
            "shaderUrl": QUrl.fromLocalFile(str(shader)),
            "materialMode": 6.0,
            "materialColor": QColor("#64717d"),
            "grainStrength": 1.0,
            "chaos": 0.65,
            "curvature": 0.82,
            "roughness": 0.36,
            "anisotropy": 0.75,
            "lightX": 0.40,
            "lightY": 0.40,
            "lightPower": 1.0,
        })
        view.setSource(QUrl.fromLocalFile(str(directory / "HeatSteelPanel.qml")))
        if view.status() != QQuickWidget.Status.Ready or view.rootObject() is None:
            raise RuntimeError("; ".join(error.toString() for error in view.errors()))
        view._shader_directory = temporary
        temporary = None
        return view
    except (ImportError, OSError, RuntimeError, subprocess.SubprocessError) as exc:
        LOGGER.warning("Heat-tinted steel unavailable; keeping themed sidebar: %s", exc)
        if isinstance(exc, subprocess.CalledProcessError):
            LOGGER.warning("qsb: %s", exc.stderr)
        if view is not None:
            view.hide()
            view.deleteLater()
        return None
    finally:
        if temporary is not None:
            temporary.cleanup()
