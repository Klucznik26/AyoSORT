# SPDX-License-Identifier: GPL-3.0-only
"""Regression checks for the 49-locale release gate; not linguistic certification."""
import json
import unittest
from string import Formatter

from core.sort_settings_logic import SettingsLogic


ROOT = SettingsLogic.base_dir()
CODES = {code for _, code, _ in SettingsLogic.get_languages()}
# Identical English spellings are permitted only for documented cognates,
# language names and standard technical terms in the base catalog.
SAME_AS_ENGLISH = {
    "ca": {"error_title"},
    "co": {"lang_hi"},
    "da": {"theme_system", "qt_type"},
    "de": {"theme_system", "lang_hi", "qt_name"},
    "es": {"error_title"},
    "fr": {"qt_type"},
    "gl": {"lang_hi"},
    "hu": {"lang_hi"},
    "lb": {"theme_system", "lang_sw", "lang_hi"},
    "nl": {"lang_sw", "lang_hi", "qt_type"},
    "no": {"theme_system", "qt_type"},
    "pt": {"lang_hi"},
    "ro": {"theme_arctic", "lang_hi"},
    "sv": {"theme_system"},
}


def read_unique(path):
    def pairs(items):
        result = {}
        for key, value in items:
            if key in result:
                raise ValueError(f"{path}: duplicate key {key}")
            result[key] = value
        return result
    return json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=pairs)


def fields(value):
    return sorted((name, spec, conv or "") for _, name, spec, conv
                  in Formatter().parse(value) if name is not None)


class LocalizationAuditTests(unittest.TestCase):
    def test_exact_inventory_and_base_catalogs(self):
        self.assertEqual(len(CODES), 49)
        files = {path.stem.removeprefix("sort_"): path for path in (ROOT / "i18n").glob("sort_*.json")}
        self.assertEqual(set(files), CODES)
        en = read_unique(files["en"])
        self.assertEqual(len(en), 133)
        for code, path in files.items():
            with self.subTest(locale=code):
                strings = read_unique(path)
                self.assertEqual(set(strings), set(en))
                for key, value in strings.items():
                    self.assertIsInstance(value, str)
                    self.assertTrue(value.strip(), key)
                    self.assertEqual(fields(value), fields(en[key]), key)
                if code != "en":
                    same = {key for key, value in strings.items() if value == en[key]}
                    self.assertLessEqual(same, SAME_AS_ENGLISH.get(code, set()))
                self.assertTrue({"lang_" + target for target in CODES} <= set(strings))

    def test_shared_catalogs_and_effective_runtime_keys(self):
        catalogs = {
            "ayo_theme_names.json": {"theme_" + key for key in
                ("dark", "light", "creative", "relax", "arctic", "system", "emerald")},
            "sort_action_names.json": {"btn_sort"} | {"auto_" + key for key in
                ("format", "orientation", "ratio", "size", "alpha", "animation")},
            "ayo_queue_order_names.json": {"name", "size", "modified", "resolution"},
            "sort_dialog_names.json": {"qt_back", "qt_forward", "qt_parent",
                "qt_new_folder", "qt_list_view", "qt_detail_view"},
        }
        for filename, required in catalogs.items():
            data = read_unique(ROOT / "assets" / filename)
            self.assertEqual(set(data), CODES, filename)
            for code, strings in data.items():
                with self.subTest(catalog=filename, locale=code):
                    self.assertEqual(set(strings), required)
                    self.assertTrue(all(isinstance(value, str) and value.strip()
                                        for value in strings.values()))
                    if filename != "ayo_queue_order_names.json":
                        runtime = SettingsLogic.get_translations(code)
                        for key, value in strings.items():
                            self.assertEqual(runtime[key], value)
        for code in CODES:
            runtime = SettingsLogic.get_translations(code)
            self.assertEqual(len(runtime), 147)
            self.assertTrue(runtime["msg_invalid_category_names"])
            for key, value in runtime.items():
                if fields(value):
                    arguments = {name: 42 if name == "count" else "test" for name, _, _ in fields(value)}
                    value.format(**arguments)

    def test_polish_and_english_copy_semantics(self):
        pl = SettingsLogic.get_translations("pl")
        self.assertEqual(pl["lang_uz"], "uzbecki")
        self.assertEqual(pl["lang_tg"], "tadżycki")
        self.assertEqual(pl["lang_mo"], "mołdawski")
        self.assertEqual(pl["lang_hi"], "hindi")
        self.assertEqual(pl["lang_cg"], "czarnogórski")
        self.assertEqual(pl["lang_isv"], "międzysłowiański")
        self.assertIn("skopiowano", pl["label_end_sorting"])
        self.assertNotIn("przeniesione", pl["label_end_sorting"])
        self.assertIn("copied", SettingsLogic.tr("label_end_sorting", lang_code="en"))
        self.assertEqual(pl["qt_name"], "Nazwa")
