<!-- credits:start -->
> **Credits & license.** Port and maintenance by [JackStar6677-1](https://github.com/JackStar6677-1) and [DrakesCraft Labs](https://github.com/SlimefunNewHorizons). Original authors: [JackStar6677](https://github.com/JackStar6677). Upstream license: **GNU General Public License v3.0** (see [LICENSE](LICENSE)). Details: [docs/UPSTREAM_ATTRIBUTION.md](docs/UPSTREAM_ATTRIBUTION.md) · Policy: [Rights & Attribution](https://github.com/SlimefunNewHorizons/.github/blob/main/RIGHTS_AND_ATTRIBUTION.md). Independent community project, not affiliated with or endorsed by the original authors or the official Slimefun team.
>
> **Créditos y licencia.** Port y mantenimiento por [JackStar6677-1](https://github.com/JackStar6677-1) y [DrakesCraft Labs](https://github.com/SlimefunNewHorizons). Autores originales: [JackStar6677](https://github.com/JackStar6677). Licencia original: **GNU General Public License v3.0**. Detalle en [docs/UPSTREAM_ATTRIBUTION.md](docs/UPSTREAM_ATTRIBUTION.md).
<!-- credits:end -->

<div align="center">

<img src="./assets/datapack-hero.svg" width="100%" alt="DrakesCraft DataPack Banner" />

# DrakesCraft DataPack (Purpur 1.21.11)

**Native Server-Side Pause Menu Dialogs System for DrakesCraft Network**

[![Minecraft](https://img.shields.io/badge/Minecraft-1.21.11-00F2FE?style=for-the-badge&logo=minecraft&logoColor=white)](https://drakescraft.cl)
[![Purpur](https://img.shields.io/badge/Server-Purpur_1.21.11-8B5CF6?style=for-the-badge&logo=openjdk&logoColor=white)](https://purpurmc.org)
[![Type](https://img.shields.io/badge/Type-100%25_Server--Side_DataPack-F5C542?style=for-the-badge)](https://github.com/SlimefunNewHorizons)

</div>

> ### 🏰 ¡Únete a la Comunidad Oficial de DrakesCraft!
> 
> * 🎮 **IP del Servidor**: `mc.drakescraft.cl` *(Java 1.21.11 & Bedrock)*
> * 💬 **Discord Oficial**: [discord.gg/drakescraft](https://discord.gg/rv3vtXZTk7)
> * 🌐 **Web & Guía**: [web.drakescraft.cl](https://web.drakescraft.cl) — 🛒 **Tienda**: [web.drakescraft.cl/store](https://web.drakescraft.cl/store.html)
> 
> *¡Juega con este addon y más de 80 expansiones optimizadas en vivo en nuestra network de supervivencia técnica!*

---

---

## Overview

The **DrakesCraft DataPack** utilizes Minecraft 1.21.11's native **Dialogs** engine and `#minecraft:pause_screen_additions` tag system to inject a custom, interactive GUI directly into the player's Escape (Pause) menu.

**Zero Client Mods Required!** Works natively out of the box for all Java Edition 1.21.11 players joining `mc.drakescraft.cl`.

### Stellarity predicate regression probe

`scripts/probe_stellarity_predicate.py` checks the void predicate shipped in an
external Stellarity ZIP on a disposable Paper server. It preserves the original
pack metadata and every version overlay, then checks the inclusive Y = -64
boundary. It copies bootstrap dependencies into a new directory and never starts
the supplied server home. Run `python -m unittest discover -s tests -v` for the
archive-tooling tests; CI runs these alongside dialog validation.

See [the runtime probe and its measured limits](docs/stellarity-void-predicate.md)
for reproduction. This checks one predicate, not the complete Stellarity pack or
its integration with other plugins.

---

## Menu Architecture

Los dialogos **se generan**, no se escriben a mano. La fuente de verdad es la tabla `MENUS` de
`scripts/generate_dialogs.py`; los `.json` son su salida. Escribirlos a mano fue lo que dejo el
datapack en treinta comandos mientras la guia de la web ya documentaba noventa y uno, sin que la
diferencia se notase.

```bash
python scripts/generate_dialogs.py    # regenera los 16 dialogos
python scripts/validate_datapack.py   # comprueba formato y referencias cruzadas
```

El menu principal reparte 114 comandos distintos en quince secciones, alineadas una a una con las
de `guia-comandos.html` en la web para que ambas digan lo mismo:

| Seccion | Dialogo | Cubre |
| --- | --- | --- |
| Lo basico | `basico_menu` | spawn, list, afk, ping, playtime, rules, motd, help |
| Casas y teletransporte | `teleport_menu` | home, sethome, delhome, back, rtp, tpa, tpahere |
| Modalidades | `modalidades_menu` | modalidades, survival, island, ob, warps, pw |
| Proteger tu base | `protection_menu` + `protection_flags_menu` | ProtectionStones completo y sus flags |
| Guardar y mover cosas | `almacenamiento_menu` | pv, enderchest, disposal y estaciones portatiles |
| Dinero y tiendas | `economy_menu` + `pay_menu` | balance, baltop, sbank, ah, qs, sell, worth |
| Trabajos y habilidades | `trabajos_menu` | jobs, quests, skills, stats |
| Kits y votos | `kits_menu` | kit, daily, vote, claim |
| Slimefun | `slimefun_menu` | sf guide, sf search, sfcalc, sfa, networks, nex, stb, dank |
| Social y chat | `social_menu` | msg, mail, ignore, team, marry, helpop |
| Traducir el chat | `traduccion_menu` | wwct, wwctci, wwctco, wwcl |
| Comodidades | `utilities_menu` + `chat_placeholders_menu` | sit, skin, hat, getpos, near, seen, itemdb |
| Lo que solo existe aqui | `exclusivo_menu` | arcana, dioses, bosswarp, cosmeticos, music, papademar |
| Beneficios de rango | `rank_menu` | fly, feed, heal, repair, cosmeticos, nick, ptime |
| Si algo no funciona | `ayuda_menu` | los tres motivos por los que un comando falla |
| Staff | `staff_menu` | vanish, inspeccion, moderacion y gamemodes |

Los comandos que necesitan un argumento usan `minecraft:dynamic/run_command` con un campo de texto
en el propio dialogo, de modo que el jugador escribe el nombre de la casa o del jugador ahi mismo
en vez de tener que cerrar el menu.

El datapack es una interfaz; no concede permisos. Los kits los declara y valida Odysseia, no Essentials.

---

## Installation

1. Copy the `DrakesCraft_DataPack` directory into your world's datapacks folder:
   ```text
   <server-root>/world/datapacks/DrakesCraft_DataPack
   ```
2. Execute `/reload` in-game or restart your Purpur 1.21.11 server.
3. Open the pause menu in-game to access the **DrakesCraft** hub!

---

## Mojang 1.21.11 Dialog Codec

The pack targets data pack format `94.1`. Menus use `minecraft:multi_action`,
`actions`, and `minecraft:show_dialog` for navigation:

```json
{
  "type": "minecraft:multi_action",
  "title": {
    "text": "Titulo del menu",
    "bold": true,
    "color": "gold"
  },
  "body": {
    "type": "minecraft:plain_message",
    "contents": {
      "text": "Menu description or instructions here."
    }
  },
  "inputs": [
    {
      "type": "minecraft:text",
      "key": "input_key",
      "label": {
        "text": "Input Label:"
      }
    }
  ],
  "actions": [
    {
      "label": {"text": "Open economy"},
      "action": {
        "type": "minecraft:show_dialog",
        "dialog": "drakescraft:economy_menu"
      }
    }
  ]
}
```

Run `python scripts/validate_datapack.py` before deployment. The validator checks
pack version, JSON structure, input keys, action payloads, every internal dialog
reference, and client-unsafe decorative symbols. Dialog text intentionally uses
plain client-safe labels so it renders equally on supported resource packs.

## Production Compatibility Tools

DrakesCraft also ships a reproducible repair for the third-party **Villages
Revamped 1.21.11 v2.7** archive. That release contains six swamp jigsaw blocks
which incorrectly reference the nonexistent `minecraft:village/swamp/decor`
and `minecraft:village/swamp/streets` pools. On Purpur 1.21.11 this produces
missing-template-pool warnings while new terrain is generated.

Run the tool against a backed-up source archive and deploy only its verified
output:

```bash
python -m venv .venv-tools
.venv-tools/bin/pip install -r requirements-tools.txt
.venv-tools/bin/python scripts/patch_villages_revamped.py \
  "Villages Revamped 1.21.11 v2.7.fixed.zip" \
  "Villages Revamped 1.21.11 v2.7.fixed2.zip"
```

The patcher changes only those six NBT pool values, preserves every other ZIP
entry, checks the expected correction count, scans for stale namespaces, and
runs a ZIP integrity test before reporting success.

### Dungeons and Taverns chart watchdog protection

The upstream chart mechanic runs `minecraft:exploration_map` synchronously when
a player unfolds a chart. Its default 50-chunk search caused 10–40 second
watchdog stalls in production. Build a reversible server-safe archive with an
8-chunk search bound:

```bash
.venv-tools/bin/python scripts/patch_dungeons_taverns_maps.py \
  "Dungeons and Taverns v5.1.0.zip" \
  "Dungeons and Taverns v5.1.0.fixed-maps.zip"
```

The patcher touches only `nova_structures` map loot tables, preserves chart
behavior for nearby structures, validates every affected JSON document, tests
ZIP integrity, and refuses to publish an archive when no expected target exists.

### Main-Thread Datapack Tick Optimizer (Purpur 26.2 / Season 2)

For Season 2 (`26.2`), `scripts/build_tick_optimizer.py` builds the
`DrakesCraft_TickOptimizer` override datapack (or `.zip`) that eliminates redundant
per-tick full-server `@e` scans and entity-NBT serializations across **Stellarity 6.0.1**,
**Incendium 5.5.1**, and **SVM Powers 1.86.1**:

```bash
python3 scripts/build_tick_optimizer.py DrakesCraft_TickOptimizer
```

Key optimizations:
- **Stellarity (`stellarity:entity/main` & `#stellarity:entity_awareness_checks`)**: Adds `#stellarity:end_variant_animals` to `#stellarity:entity_awareness_checks` and filters `stellarity:entity/main` by `tag=!stellarity.aware,tag=!smithed.entity` before evaluating `predicate=stellarity:entity/end_variant_animals`, preventing per-tick full NBT serialization (`Entity.saveWithoutId`) of Overworld farm animals.
- **Incendium (`incendium:clocks/main` & `incendium:technical/entity_id/reset`)**: Re-initializes `in.eid` on already-checked mobs directly inside `incendium:technical/entity_id/reset` when `$current.id` wraps at `32768`, removing the per-tick `@e[type=#incendium:mobs_no_player] unless score @s in.eid matches 0..32767` sweep from the 1-tick clock.
- **SVM Powers (`svm_ep:tick`)**: Narrows player-only, `item_display`-only, `marker`-only, and `svm_ep.black_hole`-only selectors, evaluates `scores={...}` before `if entity @s[predicate=!svm_ep:time_stopped]`, filters `tag @e[tag=executor] remove executor` / `tag @e[tag=same_id] remove same_id`. `input:slot_change/track` is intentionally left upstream: it runs once per player, and players without a power still need hotbar tracking to select the moveset/menu slots.

---

<div align="center">

**DrakesCraft Labs** · Chile · Led by [**JackStar6677-1**](https://github.com/JackStar6677-1)

</div>

---

## 📄 License & Upstream Attribution

This project is a sovereign fork maintained by [**JackStar6677-1**](https://github.com/JackStar6677-1) under [**DrakesCraft Labs**](https://github.com/SlimefunNewHorizons).

- **Original Project:** Created by the upstream authors and the open-source community.
- **DrakesCraft Optimizations:** Modernized for Paper/Purpur 1.21.11+, Java 21, high concurrency, asynchronous safety, and exploit/duplication prevention.
- **License:** Distributed under the original **GNU General Public License v3.0 (GPLv3)** (or original upstream license). See the [LICENSE](LICENSE) file for complete terms.
