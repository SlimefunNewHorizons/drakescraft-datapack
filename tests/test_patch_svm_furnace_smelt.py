"""Regression tests for the SVM Powers furnace_smelt item-modifier override."""

from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path
from zipfile import ZipFile

from scripts.patch_svm_furnace_smelt import (
    DEFAULT_SMELTABLE_VALUES,
    ITEM_MODIFIER_REL,
    SMELTABLE_TAG_REF,
    SMELTABLE_TAG_REL,
    UPSTREAM_MODIFIER,
    write_overrides,
)


class PatchSvmFurnaceSmeltTest(unittest.TestCase):
    """Verify smelting tag extraction, Bukkit custom-data guard, and fail-closed checks."""

    def _write_svm_zip(self, directory: Path, payload: object) -> Path:
        svm_zip = directory / "SVM_Powers.zip"
        with ZipFile(svm_zip, "w") as archive:
            archive.writestr(UPSTREAM_MODIFIER, json.dumps(payload))
        return svm_zip

    def _write_server_jar(self, directory: Path, recipes: dict[str, dict[str, object]]) -> Path:
        jar = directory / "server.jar"
        with ZipFile(jar, "w") as archive:
            for name, recipe in recipes.items():
                archive.writestr(f"data/minecraft/recipe/{name}.json", json.dumps(recipe))
        return jar

    def test_writes_guarded_modifier_and_excludes_iron_nugget(self) -> None:
        with tempfile.TemporaryDirectory() as raw_dir:
            tmp = Path(raw_dir)
            pack = tmp / "DrakesCraft_SvmFiltro"
            svm_zip = self._write_svm_zip(tmp, [{"function": "minecraft:furnace_smelt"}])

            tag_path, mod_path = write_overrides(pack, svm_zip=svm_zip)
            self.assertEqual(tag_path, pack / SMELTABLE_TAG_REL)
            self.assertEqual(mod_path, pack / ITEM_MODIFIER_REL)

            tag = json.loads(tag_path.read_text(encoding="utf-8"))
            self.assertFalse(tag["replace"])
            self.assertIn("minecraft:raw_iron", tag["values"])
            self.assertIn("#minecraft:smelts_to_glass", tag["values"])
            self.assertNotIn("minecraft:iron_nugget", tag["values"])
            self.assertEqual(len(tag["values"]), len(DEFAULT_SMELTABLE_VALUES))

            modifier = json.loads(mod_path.read_text(encoding="utf-8"))
            self.assertEqual(len(modifier), 1)
            entry = modifier[0]
            self.assertEqual(entry["function"], "minecraft:furnace_smelt")
            conditions = entry["conditions"]
            self.assertEqual(len(conditions), 2)
            self.assertEqual(
                conditions[0]["predicate"]["equipment"]["mainhand"]["items"],
                SMELTABLE_TAG_REF,
            )
            self.assertEqual(conditions[1]["condition"], "minecraft:inverted")
            self.assertIn(
                "PublicBukkitValues",
                conditions[1]["term"]["predicate"]["equipment"]["mainhand"]["predicates"]["minecraft:custom_data"],
            )

    def test_extracts_ingredients_from_server_jar(self) -> None:
        with tempfile.TemporaryDirectory() as raw_dir:
            tmp = Path(raw_dir)
            jar = self._write_server_jar(
                tmp,
                {
                    "iron_ingot": {"type": "minecraft:smelting", "ingredient": "minecraft:raw_iron"},
                    "glass": {"type": "minecraft:smelting", "ingredient": "#minecraft:smelts_to_glass"},
                    "multi": {"type": "minecraft:smelting", "ingredient": ["minecraft:beef", "minecraft:cod"]},
                    "blasting_only": {"type": "minecraft:blasting", "ingredient": "minecraft:iron_nugget"},
                },
            )
            pack = tmp / "pack"
            tag_path, _ = write_overrides(pack, server_jar=jar)
            tag = json.loads(tag_path.read_text(encoding="utf-8"))
            self.assertEqual(
                tag["values"],
                ["#minecraft:smelts_to_glass", "minecraft:beef", "minecraft:cod", "minecraft:raw_iron"],
            )

    def test_fails_closed_when_upstream_already_has_conditions(self) -> None:
        with tempfile.TemporaryDirectory() as raw_dir:
            tmp = Path(raw_dir)
            svm_zip = self._write_svm_zip(
                tmp,
                [{"function": "minecraft:furnace_smelt", "conditions": [{"condition": "minecraft:survives_explosion"}]}],
            )
            with self.assertRaises(SystemExit):
                write_overrides(tmp / "pack", svm_zip=svm_zip)


if __name__ == "__main__":
    unittest.main()
