# SPDX-License-Identifier: GPL-3.0-only
"""Keep the application and source archive version synchronized."""
import ast
import unittest
from pathlib import Path

from core.sort_version import APP_VERSION
from gui.sort_main_ui import MainUI
from tools.build_release import APP_VERSION as ARCHIVE_VERSION


class ReleaseVersionTests(unittest.TestCase):
    def test_version_consistency(self):
        self.assertEqual(APP_VERSION, "1.8.5")
        self.assertEqual(MainUI.VERSION, APP_VERSION)
        self.assertEqual(ARCHIVE_VERSION, APP_VERSION)
        root = Path(__file__).resolve().parent.parent
        source = ast.parse((root / "AyoSort.py").read_text(encoding="utf-8"))
        calls = [
            node for node in ast.walk(source)
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
            and node.func.attr == "setApplicationVersion"
        ]
        self.assertEqual(len(calls), 1)
        self.assertIsInstance(calls[0].args[0], ast.Name)
        self.assertEqual(calls[0].args[0].id, "APP_VERSION")
        self.assertTrue((root / "README.md").read_text(encoding="utf-8").startswith(
            f"# AyoSORT {APP_VERSION} "
        ))
