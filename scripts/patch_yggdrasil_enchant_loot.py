"""Write loot-table overrides that stop Yggdrasil 7.1.0 enchant_randomly WARN spam.

Yggdrasil equips tridents with ``#yggdrasil:equipment/item/sword`` plus
``only_compatible`` (no sword enchantment fits a trident) and rolls Vanaheim
books from the empty ``#yggdrasil:structure/vanaheim/ominous_vault`` tag. Each
roll logs ``Couldn't find a compatible enchantment for 1 minecraft:<item>``.
The ominous trident table makes the same mistake in enchant_with_levels
(silently unenchanted). Tridents switch to the pack's own trident tag; the
Vanaheim books drop the no-op function, so their output is unchanged.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from zipfile import ZipFile


LOOT = "data/yggdrasil/loot_table/"
SWORD_TAG = "#yggdrasil:equipment/item/sword"
TRIDENT_TAG = "#yggdrasil:equipment/item/trident"
EMPTY_TAG = "#yggdrasil:structure/vanaheim/ominous_vault"
TRIDENT_TABLES = (
    "generic/equipment/normal/item/trident.json",
    "generic/equipment/ominous/item/trident.json",
)
BOOK_TABLES = (
    "vanaheim/enchanted_book/ominous_vault.json",
    "vanaheim/treasure/vanir_blessing.json",
)


def _is_enchant_randomly(value: object) -> bool:
    return isinstance(value, dict) and value.get("function") == "minecraft:enchant_randomly"


def fix_tree(value: object) -> int:
    """Retarget sword options (only called on trident tables) and drop empty-tag rolls; return the change count."""
    changed = 0
    if isinstance(value, dict):
        functions = value.get("functions")
        if isinstance(functions, list):
            kept = [f for f in functions if not (_is_enchant_randomly(f) and f.get("options") == EMPTY_TAG)]
            changed += len(functions) - len(kept)
            if kept:
                value["functions"] = kept
            else:
                del value["functions"]
        if value.get("options") == SWORD_TAG:
            value["options"] = TRIDENT_TAG
            changed += 1
        for child in value.values():
            changed += fix_tree(child)
    elif isinstance(value, list):
        for child in value:
            changed += fix_tree(child)
    return changed


def write_overrides(yggdrasil_zip: Path, pack_dir: Path) -> dict[str, int]:
    """Write patched copies of the affected tables into an override pack; fail if any is a no-op."""
    result: dict[str, int] = {}
    with ZipFile(yggdrasil_zip) as source:
        for name in TRIDENT_TABLES + BOOK_TABLES:
            table = json.loads(source.read(LOOT + name).decode("utf-8-sig"))
            changed = fix_tree(table)
            if not changed:
                raise SystemExit(f"{name}: nothing to patch (upstream changed?)")
            target = pack_dir / LOOT / name
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(json.dumps(table, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
            result[name] = changed
    return result


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("yggdrasil_zip", type=Path)
    parser.add_argument("pack_dir", type=Path, help="override pack loaded after Yggdrasil (DrakesCraft_YggdrasilFix)")
    args = parser.parse_args()
    for name, changed in write_overrides(args.yggdrasil_zip, args.pack_dir).items():
        print(f"{changed} change(s): {LOOT}{name}")


if __name__ == "__main__":
    main()
