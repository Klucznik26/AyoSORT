# SPDX-License-Identifier: GPL-3.0-only
# Copyright (C) 2026 Marek Zubrzycki (Klucznik MZ)
import os
import unittest

from PySide6.QtGui import QPixmap
from PySide6.QtWidgets import QApplication, QCheckBox, QPushButton, QToolButton

from gui.sort_batch_ui import SortIconButton
from gui.sort_cabochon_ui import CabochonOptionUI
from gui.sort_silver_orbit_ui import SilverOrbitOverlay, install_silver_orbit

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")


class SilverOrbitTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])
        install_silver_orbit(cls.app)

    def test_all_button_types_and_circular_badges(self):
        controller = self.app._ayosort_silver_orbit
        buttons = [
            QPushButton("Folder"), QToolButton(),
            SortIconButton(QPixmap(), "#4CAF50"),
            CabochonOptionUI("dark", "Dark", "dark", size=94),
        ]
        check = QCheckBox()
        try:
            self.assertFalse(controller._eligible(check))
            for button in buttons:
                self.assertTrue(controller._eligible(button))
                button.show()
                controller._start(button)
                self.assertIs(controller._target, button)
                self.assertTrue(controller._timer.isActive())
                self.assertIsInstance(controller._overlay, SilverOrbitOverlay)
                self.assertGreater(controller._overlay._track().length(), 0)
                controller._stop()
                self.assertFalse(controller._timer.isActive())
            badge = buttons[2]
            self.assertEqual(badge.orbit_outline().width(), 48)
            self.assertEqual(badge.orbit_outline().height(), 48)
        finally:
            controller._stop()
            for button in buttons:
                button.close()
            check.close()

    def test_single_controller_and_disabled_buttons(self):
        controller = self.app._ayosort_silver_orbit
        install_silver_orbit(self.app)
        self.assertIs(self.app._ayosort_silver_orbit, controller)
        button = QPushButton("Undo")
        try:
            button.show()
            button.setEnabled(False)
            controller._start(button)
            self.assertIsNone(controller._target)
            self.assertFalse(controller._timer.isActive())
        finally:
            controller._stop()
            button.close()
