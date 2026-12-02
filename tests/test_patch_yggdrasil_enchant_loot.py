"""Regression tests for the Yggdrasil enchant_randomly loot overrides."""

from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path
from zipfile import ZipFile

from scripts.patch_yggdrasil_enchant_loot import (
    BOOK_TABLES,
    EMPTY_TAG,
    LOOT,
    SWORD_TAG,
    TRIDENT_TABLES,
    TRIDENT_TAG,
    write_overrides,
)


def _table(functions: list[dict[str, object]]) -> dict[str, object]:
    return {"pools": [{"entries": [{"type": "minecraft:item", "name": "minecraft:book", "functions": functions}]}]}


class PatchYggdrasilEnchantLootTest(unittest.TestCase):
    """Verify targeted fixes and fail-closed behavior on upstream drift."""

    def _write_zip(self, directory: str, tables: dict[str, object]) -> Path:
        source = Path(directory) / "Yggdrasil.zip"
        with ZipFile(source, "w") as archive:
            for name, table in tables.items():
                archive.writestr(LOOT + name, json.dumps(table))
        return source

    def test_retargets_tridents_and_drops_empty_book_rolls(self) -> None:
        roll_sword = {"function": "minecraft:enchant_randomly", "options": SWORD_TAG, "only_compatible": True}
        roll_empty = {"function": "minecraft:enchant_randomly", "options": EMPTY_TAG, "only_compatible": True}
        rename = {"function": "minecraft:set_name", "name": "Vanir Blessing"}
        tables = {name: _table([dict(roll_sword)]) for name in TRIDENT_TABLES}
        tables[BOOK_TABLES[0]] = _table([dict(roll_empty)])
        tables[BOOK_TABLES[1]] = _table([dict(roll_empty), rename])
        with tempfile.TemporaryDirectory() as directory:
            pack = Path(directory) / "pack"
            write_overrides(self._write_zip(directory, tables), pack)
            read = lambda name: json.loads((pack / LOOT / name).read_text())["pools"][0]["entries"][0]
            for name in TRIDENT_TABLES:
                self.assertEqual(read(name)["functions"][0]["options"], TRIDENT_TAG)
            self.assertNotIn("functions", read(BOOK_TABLES[0]))
            self.assertEqual(read(BOOK_TABLES[1])["functions"], [rename])

    def test_fails_when_upstream_already_fixed(self) -> None:
        fixed = _table([{"function": "minecraft:enchant_randomly", "options": TRIDENT_TAG}])
        tables = {name: fixed for name in TRIDENT_TABLES + BOOK_TABLES}
        with tempfile.TemporaryDirectory() as directory:
            with self.assertRaises(SystemExit):
                write_overrides(self._write_zip(directory, tables), Path(directory) / "pack")


if __name__ == "__main__":
    unittest.main()
