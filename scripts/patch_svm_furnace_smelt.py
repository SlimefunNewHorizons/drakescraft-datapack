"""Write item-modifier and item-tag overrides that stop SVM Powers furnace_smelt WARN spam.

SVM Powers 1.86.1 checks whether the player's held item is smeltable by running
``item modify entity @s[scores={svm_ep.mana=15..}] weapon svm_ep:furnace_smelt``
unconditionally in ``svm_ep:power/fire/ability/use/1`` and
``svm_ep:power/copy/power/fire/use``. Whenever the player holds a non-smeltable
item (for example ``minecraft:iron_nugget``), vanilla ``SmeltItemFunction`` logs
``Couldn't smelt <count> <item> because there is no smelting recipe``.

This builder writes two files into an override datapack (such as
``DrakesCraft_SvmFiltro``):

1. ``data/drakescraft/tags/item/svm_smeltable.json`` — exact vanilla smelting
   ingredients extracted from the target Paper/Purpur 26.2 server JAR (or a
   verified 26.2 fallback list when no JAR is passed).
2. ``data/svm_ep/item_modifier/furnace_smelt.json`` — guards
   ``minecraft:furnace_smelt`` so it only executes when the entity's mainhand
   item is in ``#drakescraft:svm_smeltable`` and does not carry Bukkit/Slimefun
   ``PublicBukkitValues`` custom data.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from zipfile import ZipFile


ITEM_MODIFIER_REL = Path("data/svm_ep/item_modifier/furnace_smelt.json")
SMELTABLE_TAG_REL = Path("data/drakescraft/tags/item/svm_smeltable.json")
SMELTABLE_TAG_REF = "#drakescraft:svm_smeltable"
UPSTREAM_MODIFIER = "data/svm_ep/item_modifier/furnace_smelt.json"

# Verified Minecraft 26.2 vanilla smelting recipe ingredients (from paper-26.2.jar).
DEFAULT_SMELTABLE_VALUES: tuple[str, ...] = (
    "#minecraft:leaves",
    "#minecraft:logs_that_burn",
    "#minecraft:smelts_to_glass",
    "minecraft:ancient_debris",
    "minecraft:basalt",
    "minecraft:beef",
    "minecraft:black_terracotta",
    "minecraft:blue_terracotta",
    "minecraft:brown_terracotta",
    "minecraft:cactus",
    "minecraft:chainmail_boots",
    "minecraft:chainmail_chestplate",
    "minecraft:chainmail_helmet",
    "minecraft:chainmail_leggings",
    "minecraft:chicken",
    "minecraft:chorus_fruit",
    "minecraft:clay",
    "minecraft:clay_ball",
    "minecraft:coal_ore",
    "minecraft:cobbled_deepslate",
    "minecraft:cobblestone",
    "minecraft:cod",
    "minecraft:copper_axe",
    "minecraft:copper_boots",
    "minecraft:copper_chestplate",
    "minecraft:copper_helmet",
    "minecraft:copper_hoe",
    "minecraft:copper_horse_armor",
    "minecraft:copper_leggings",
    "minecraft:copper_nautilus_armor",
    "minecraft:copper_ore",
    "minecraft:copper_pickaxe",
    "minecraft:copper_shovel",
    "minecraft:copper_spear",
    "minecraft:copper_sword",
    "minecraft:cyan_terracotta",
    "minecraft:deepslate_bricks",
    "minecraft:deepslate_coal_ore",
    "minecraft:deepslate_copper_ore",
    "minecraft:deepslate_diamond_ore",
    "minecraft:deepslate_emerald_ore",
    "minecraft:deepslate_gold_ore",
    "minecraft:deepslate_iron_ore",
    "minecraft:deepslate_lapis_ore",
    "minecraft:deepslate_redstone_ore",
    "minecraft:deepslate_tiles",
    "minecraft:diamond_ore",
    "minecraft:emerald_ore",
    "minecraft:gold_ore",
    "minecraft:golden_axe",
    "minecraft:golden_boots",
    "minecraft:golden_chestplate",
    "minecraft:golden_helmet",
    "minecraft:golden_hoe",
    "minecraft:golden_horse_armor",
    "minecraft:golden_leggings",
    "minecraft:golden_nautilus_armor",
    "minecraft:golden_pickaxe",
    "minecraft:golden_shovel",
    "minecraft:golden_spear",
    "minecraft:golden_sword",
    "minecraft:gray_terracotta",
    "minecraft:green_terracotta",
    "minecraft:iron_axe",
    "minecraft:iron_boots",
    "minecraft:iron_chestplate",
    "minecraft:iron_helmet",
    "minecraft:iron_hoe",
    "minecraft:iron_horse_armor",
    "minecraft:iron_leggings",
    "minecraft:iron_nautilus_armor",
    "minecraft:iron_ore",
    "minecraft:iron_pickaxe",
    "minecraft:iron_shovel",
    "minecraft:iron_spear",
    "minecraft:iron_sword",
    "minecraft:kelp",
    "minecraft:lapis_ore",
    "minecraft:light_blue_terracotta",
    "minecraft:light_gray_terracotta",
    "minecraft:lime_terracotta",
    "minecraft:magenta_terracotta",
    "minecraft:mutton",
    "minecraft:nether_bricks",
    "minecraft:nether_gold_ore",
    "minecraft:nether_quartz_ore",
    "minecraft:netherrack",
    "minecraft:orange_terracotta",
    "minecraft:pink_terracotta",
    "minecraft:polished_blackstone_bricks",
    "minecraft:porkchop",
    "minecraft:potato",
    "minecraft:purple_terracotta",
    "minecraft:quartz_block",
    "minecraft:rabbit",
    "minecraft:raw_copper",
    "minecraft:raw_gold",
    "minecraft:raw_iron",
    "minecraft:red_sandstone",
    "minecraft:red_terracotta",
    "minecraft:redstone_ore",
    "minecraft:resin_clump",
    "minecraft:salmon",
    "minecraft:sandstone",
    "minecraft:sea_pickle",
    "minecraft:stone",
    "minecraft:stone_bricks",
    "minecraft:wet_sponge",
    "minecraft:white_terracotta",
    "minecraft:yellow_terracotta",
)


def extract_smelting_ingredients(server_jar: Path) -> list[str]:
    """Read all minecraft:smelting recipe ingredients from a Paper/Purpur/vanilla server JAR."""
    ingredients: set[str] = set()
    with ZipFile(server_jar) as archive:
        for name in archive.namelist():
            if not (name.startswith("data/minecraft/recipe/") and name.endswith(".json")):
                continue
            recipe = json.loads(archive.read(name))
            if recipe.get("type") != "minecraft:smelting":
                continue
            raw = recipe.get("ingredient")
            if isinstance(raw, str):
                ingredients.add(raw)
            elif isinstance(raw, list):
                for entry in raw:
                    if isinstance(entry, str):
                        ingredients.add(entry)
    if not ingredients:
        raise SystemExit(f"No minecraft:smelting recipes found in {server_jar}")
    return sorted(ingredients)


def verify_upstream_unconditional(svm_zip: Path) -> None:
    """Fail closed if the upstream SVM Powers zip no longer has an unguarded furnace_smelt modifier."""
    with ZipFile(svm_zip) as archive:
        if UPSTREAM_MODIFIER not in archive.namelist():
            raise SystemExit(f"Missing {UPSTREAM_MODIFIER} in {svm_zip}")
        modifier = json.loads(archive.read(UPSTREAM_MODIFIER))
    if not isinstance(modifier, list) or not modifier:
        raise SystemExit(f"Unexpected modifier structure in {svm_zip}: {modifier!r}")
    first = modifier[0]
    if not isinstance(first, dict) or first.get("function") != "minecraft:furnace_smelt":
        raise SystemExit(f"Unexpected modifier entry in {svm_zip}: {first!r}")
    if first.get("conditions"):
        raise SystemExit(f"Upstream {UPSTREAM_MODIFIER} already defines conditions; review before overriding")


def build_smeltable_tag(values: list[str] | tuple[str, ...]) -> dict[str, object]:
    """Build the #drakescraft:svm_smeltable item tag JSON payload."""
    return {
        "replace": False,
        "values": sorted(set(values)),
    }


def build_guarded_item_modifier() -> list[dict[str, object]]:
    """Build the guarded svm_ep:furnace_smelt item modifier JSON payload."""
    return [
        {
            "function": "minecraft:furnace_smelt",
            "conditions": [
                {
                    "condition": "minecraft:entity_properties",
                    "entity": "this",
                    "predicate": {
                        "equipment": {
                            "mainhand": {
                                "items": SMELTABLE_TAG_REF,
                            }
                        }
                    },
                },
                {
                    "condition": "minecraft:inverted",
                    "term": {
                        "condition": "minecraft:entity_properties",
                        "entity": "this",
                        "predicate": {
                            "equipment": {
                                "mainhand": {
                                    "predicates": {
                                        "minecraft:custom_data": {
                                            "PublicBukkitValues": {}
                                        }
                                    }
                                }
                            }
                        },
                    },
                },
            ],
        }
    ]


def write_overrides(
    output_pack: Path,
    *,
    server_jar: Path | None = None,
    svm_zip: Path | None = None,
) -> tuple[Path, Path]:
    """Write the item tag and guarded item modifier into output_pack."""
    if svm_zip is not None:
        verify_upstream_unconditional(svm_zip)
    values = extract_smelting_ingredients(server_jar) if server_jar is not None else list(DEFAULT_SMELTABLE_VALUES)

    tag_path = output_pack / SMELTABLE_TAG_REL
    modifier_path = output_pack / ITEM_MODIFIER_REL
    tag_path.parent.mkdir(parents=True, exist_ok=True)
    modifier_path.parent.mkdir(parents=True, exist_ok=True)

    tag_path.write_text(json.dumps(build_smeltable_tag(values), indent=2) + "\n", encoding="utf-8")
    modifier_path.write_text(json.dumps(build_guarded_item_modifier(), indent=2) + "\n", encoding="utf-8")
    return tag_path, modifier_path


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output_pack", type=Path, help="Target override datapack directory (e.g. DrakesCraft_SvmFiltro)")
    parser.add_argument("--server-jar", type=Path, default=None, help="Optional Paper/Purpur 26.2 JAR to extract vanilla smelting recipes from")
    parser.add_argument("--svm-zip", type=Path, default=None, help="Optional SVM Powers datapack ZIP to verify upstream modifier before writing")
    args = parser.parse_args(argv)
    tag_path, modifier_path = write_overrides(args.output_pack, server_jar=args.server_jar, svm_zip=args.svm_zip)
    print(f"Wrote {tag_path} and {modifier_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
