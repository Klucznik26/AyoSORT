# SPDX-License-Identifier: GPL-3.0-only
# Copyright (C) 2026 Marek Zubrzycki (Klucznik MZ)
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from PIL import Image

from core.sort_automatic_logic import classify_image, ratio_bucket, size_bucket
from core.sort_batch_files import BatchFiles
from core.sort_session_logic import SortSessionLogic
from core.sort_settings_logic import SettingsLogic


class AutomaticSortTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.source = self.root / "source"
        self.source.mkdir()
        for name, value in (("config_path", self.root / "settings.json"),
                            ("legacy_config_path", self.root / "missing.json"),
                            ("repository_config_path", self.root / "missing2.json")):
            mock = patch.object(SettingsLogic, name, return_value=value)
            mock.start()
            self.addCleanup(mock.stop)
        SettingsLogic.save({"language": "pl"})
        Image.new("RGB", (160, 90), "red").save(self.source / "landscape.png")
        Image.new("RGBA", (90, 160), (0, 0, 255, 0)).save(self.source / "portrait.png")
        Image.new("RGBA", (90, 90), (255, 0, 0, 255)).save(self.source / "square.png")
        self.session = SortSessionLogic()
        self.assertTrue(self.session.load_folder(str(self.source)))

    def test_six_modes(self):
        path = self.source / "landscape.png"
        self.assertEqual(classify_image(path, "format"), "PNG")
        self.assertEqual(classify_image(path, "orientation"), "Landscape")
        self.assertEqual(classify_image(path, "ratio"), "16x9")
        self.assertEqual(classify_image(path, "size"), "Under-1-MB")
        self.assertEqual(classify_image(path, "animation"), "Static")
        self.assertEqual(classify_image(self.source / "portrait.png", "alpha"), "Transparent")
        self.assertEqual(classify_image(self.source / "square.png", "alpha"), "Opaque")
        self.assertEqual(classify_image(self.source / "square.png", "orientation"), "Square")
        self.assertEqual(ratio_bucket(1920, 1081), "16x9")
        self.assertEqual(ratio_bucket(1080, 1920), "9x16")
        self.assertEqual(ratio_bucket(117, 100), "Other")
        self.assertEqual(size_bucket(1_000_000), "1-5-MB")
        self.assertEqual(size_bucket(5_000_000), "5-10-MB")
        self.assertEqual(size_bucket(10_000_000), "10-MB-and-over")

    def test_detected_format_and_animation_and_exif(self):
        fake = self.source / "misnamed.jpg"
        Image.new("RGB", (40, 20)).save(fake, format="PNG")
        self.assertEqual(classify_image(fake, "format"), "PNG")
        animated = self.source / "moving.gif"
        Image.new("RGB", (10, 10), "red").save(
            animated, save_all=True, append_images=[Image.new("RGB", (10, 10), "blue")],
            duration=100, loop=0,
        )
        self.assertEqual(classify_image(animated, "animation"), "Animated")
        rotated = self.source / "rotated.jpg"
        exif = Image.Exif()
        exif[274] = 6
        Image.new("RGB", (40, 20)).save(rotated, exif=exif)
        self.assertEqual(classify_image(rotated, "orientation"), "Portrait")

    def test_grouped_undo_survives_restart_and_manual_queue(self):
        self.assertTrue(self.session.sort_current("good"))
        remaining = self.session.remaining_paths()
        self.assertEqual(self.session.sort_automatic("orientation"), 3)
        self.assertEqual(self.session.remaining_paths(), remaining)
        self.session.cycle_sort()
        restored = SortSessionLogic()
        self.assertTrue(restored.restored)
        self.assertTrue(restored.undo_last_sort())
        self.assertEqual(list((self.source / "SORT" / "Automatic").rglob("*.png")), [])
        self.assertTrue((self.source / "SORT" / "Dobre" / "landscape.png").exists())
        self.assertTrue(restored.undo_last_sort())
        self.assertEqual(len(restored.remaining_paths()), 3)
        self.assertTrue(all((self.source / name).is_file() for name in
                            ("landscape.png", "portrait.png", "square.png")))

    def test_existing_files_and_modified_copy_protected(self):
        existing = self.source / "SORT" / "Automatic" / "format" / "PNG" / "landscape.png"
        existing.parent.mkdir(parents=True)
        existing.write_bytes(b"existing")
        self.session.sort_automatic("format")
        copied = existing.with_name("landscape_1.png")
        self.assertTrue(copied.exists())
        copied.write_bytes(b"edited")
        with self.assertRaises(OSError):
            self.session.undo_last_sort()
        self.assertEqual(existing.read_bytes(), b"existing")
        self.assertEqual(copied.read_bytes(), b"edited")
        self.assertTrue(existing.with_name("square.png").exists())

    def test_partial_run_can_be_undone_after_restart(self):
        original = BatchFiles.copy_image
        calls = 0

        def fail_second(source, destination):
            nonlocal calls
            calls += 1
            if calls == 2:
                raise OSError("simulated failure")
            return original(source, destination)

        with patch.object(BatchFiles, "copy_image", side_effect=fail_second):
            with self.assertRaises(OSError):
                self.session.sort_automatic("format")
        restored = SortSessionLogic()
        self.assertTrue(restored.undo_last_sort())
        self.assertEqual(list((self.source / "SORT" / "Automatic").rglob("*.png")), [])
        self.assertEqual(len(restored.remaining_paths()), 3)
