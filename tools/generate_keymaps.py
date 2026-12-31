"""Regenerate config/keymaps.json for SPT 5.0.x from the server's own database.

SPT 5.0 (EFT 1.3.5.1) ships the handbook with per-map sub categories below the
"Mechanical keys" and "Electronic keys" categories.  This script reads those
categories, flattens them into one entry per map and writes the keymaps.json the
KeyClassify mod consumes, so a game update can be picked up without editing code.

Usage:
    python tools/generate_keymaps.py [--database E:/TKF/SPT_Runtime/SPT_Data/database]
                                    [--output src/SPT-KeyClassify/config/keymaps.json]
"""

from __future__ import annotations

import argparse
import collections
import json
import os
import sys

KEYS_CATEGORY_ID = "5b47574386f77428ca22b342"
MECHANICAL_CATEGORY_ID = "5c518ec986f7743b68682ce2"
ELECTRONIC_CATEGORY_ID = "5c518ed586f774119a772aee"

# English vanilla category name (after stripping " [!]") -> mod map id
VANILLA_NAME_TO_MAP = {
    "Customs": "customs",
    "Factory": "factory",
    "Woods": "woods",
    "Interchange": "interchange",
    "Shoreline": "shoreline",
    "Reserve": "reserve",
    "The Lab": "laboratory",
    "Lighthouse": "lighthouse",
    "Streets of Tarkov": "streets",
    "Ground Zero": "groundzero",
    "The Labyrinth": "labyrinth",
    "Terminal": "terminal",
    "Icebreaker": "icebreaker",
}

# Output order, stable handbook category ids (never change these once released),
# display names and locale keys.  Orders continue after the vanilla key
# sub categories (120010 electronic keys, 120020 mechanical keys).
MAP_DEFINITIONS = [
    {
        "id": "customs",
        "categoryId": "6f646d000000000000000001",
        "localeKeys": ["Customs", "bigmap"],
    },
    {
        "id": "factory",
        "categoryId": "6f646d000000000000000002",
        "localeKeys": ["Factory", "factory4"],
    },
    {
        "id": "woods",
        "categoryId": "6f646d000000000000000003",
        "localeKeys": ["Woods"],
    },
    {
        "id": "interchange",
        "categoryId": "6f646d000000000000000004",
        "localeKeys": ["Interchange"],
    },
    {
        "id": "shoreline",
        "categoryId": "6f646d000000000000000005",
        "localeKeys": ["Shoreline"],
    },
    {
        "id": "reserve",
        "categoryId": "6f646d000000000000000006",
        "localeKeys": ["ReserveBase", "RezervBase"],
    },
    {
        "id": "laboratory",
        "categoryId": "6f646d000000000000000007",
        "localeKeys": ["Laboratory", "laboratory"],
    },
    {
        "id": "lighthouse",
        "categoryId": "6f646d000000000000000008",
        "localeKeys": ["Lighthouse"],
    },
    {
        "id": "streets",
        "categoryId": "6f646d000000000000000009",
        "localeKeys": ["TarkovStreets"],
    },
    {
        "id": "groundzero",
        "categoryId": "6f646d000000000000000010",
        "localeKeys": ["Sandbox", "Sandbox_high"],
    },
    {
        "id": "labyrinth",
        "categoryId": "6f646d000000000000000011",
        "localeKeys": ["Labyrinth"],
    },
    {
        "id": "terminal",
        "categoryId": "6f646d000000000000000013",
        "localeKeys": ["Terminal"],
        # No generic "Terminal" locale key in EFT 1.3.5.1; values follow the
        # game's own Terminal category name in each language it is translated.
        "names": {
            "en": "Terminal",
            "ch": "航站",
            "jp": "ターミナル",
            "ru": "Терминал",
        },
    },
    {
        "id": "icebreaker",
        "categoryId": "6f646d000000000000000014",
        "localeKeys": ["Icebreaker"],
    },
]

UNKNOWN_DEFINITION = {
    "id": "unknown",
    "categoryId": "6f646d000000000000000012",
    "names": {
        "en": "Unknown",
        "ch": "未知",
        "cz": "Neznámé",
        "es-mx": "Desconocido",
        "es": "Desconocido",
        "fr": "Inconnu",
        "ge": "Unbekannt",
        "hu": "Ismeretlen",
        "in": "Tidak diketahui",
        "it": "Sconosciuto",
        "jp": "不明",
        "kr": "알 수 없음",
        "pl": "Nieznany",
        "po": "Desconhecido",
        "ro": "Necunoscut",
        "ru": "Неизвестно",
        "sk": "Neznáme",
        "th": "ไม่ทราบ",
        "tu": "Bilinmeyen",
        "vi": "Không rõ",
    },
}


def clean_name(value: str) -> str:
    return value.replace("[!]", "").strip()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--database",
        default=r"E:/TKF/SPT_Runtime/SPT_Data/database",
        help="SPT_Data/database folder of the installed server",
    )
    parser.add_argument(
        "--output",
        default=None,
        help="Where to write keymaps.json (default: config/keymaps.json next to this repository)",
    )
    parser.add_argument("--spt-version", default="SPT 5.0.1 / EFT 1.3.5.1")
    args = parser.parse_args()

    repo_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    output = args.output or os.path.join(repo_root, "config", "keymaps.json")
    database = args.database

    with open(os.path.join(database, "templates", "handbook.json"), encoding="utf-8") as f:
        handbook = json.load(f)
    with open(os.path.join(database, "locales", "global", "en.json"), encoding="utf-8") as f:
        english = json.load(f)

    categories = {c["Id"]: c for c in handbook["Categories"]}
    children = collections.defaultdict(list)
    for category in handbook["Categories"]:
        children[category.get("ParentId")].append(category["Id"])

    def require_category(category_id: str, label: str) -> dict:
        if category_id not in categories:
            raise SystemExit(f"{label} category {category_id} is missing from handbook.json")
        return categories[category_id]

    keys_root = require_category(KEYS_CATEGORY_ID, "Keys")
    mechanical_root = require_category(MECHANICAL_CATEGORY_ID, "Mechanical keys")
    electronic_root = require_category(ELECTRONIC_CATEGORY_ID, "Electronic keys")

    for root in (mechanical_root, electronic_root):
        if root.get("ParentId") != keys_root["Id"]:
            raise SystemExit(f"{root['Id']} is no longer a child of the Keys category; handbook layout changed")

    items_by_parent = collections.defaultdict(list)
    for item in handbook["Items"]:
        items_by_parent[item["ParentId"]].append(item["Id"])

    def subtree(category_id: str) -> list[str]:
        result = [category_id]
        for child in children[category_id]:
            result.extend(subtree(child))
        return result

    keys_subtree = set(subtree(KEYS_CATEGORY_ID))

    # ---- collect vanilla per-map groups under mechanical / electronic keys ----
    map_keys: dict[str, list[str]] = collections.defaultdict(list)
    map_icons: dict[str, str] = {}
    map_levels: dict[str, int] = collections.defaultdict(int)
    leftovers: list[str] = []

    def walk_key_group(category: dict, root: dict) -> None:
        name_en = clean_name(english.get(category["Id"], ""))
        map_id = VANILLA_NAME_TO_MAP.get(name_en)
        if map_id is None:
            raise SystemExit(
                f"Unmapped vanilla key category {category['Id']} ({name_en!r}); add it to VANILLA_NAME_TO_MAP and MAP_DEFINITIONS"
            )

        level = category.get("RagfairLevelToTrade") or root.get("RagfairLevelToTrade") or 0
        map_levels[map_id] = max(map_levels[map_id], int(level))
        if map_id not in map_icons and category.get("Icon"):
            map_icons[map_id] = category["Icon"]

        # Direct items plus anything nested deeper (currently none, but stay safe).
        for sub in subtree(category["Id"]):
            for tpl in items_by_parent.get(sub, []):
                map_keys[map_id].append(tpl)

    for root in (mechanical_root, electronic_root):
        for child_id in children[root["Id"]]:
            walk_key_group(categories[child_id], root)
        leftovers.extend(items_by_parent.get(root["Id"], []))

    unknown_keys = []
    for tpl in leftovers:
        unknown_keys.append(tpl)

    # ---- sanity checks ----
    all_assigned = [tpl for tpls in map_keys.values() for tpl in tpls]
    duplicates = [tpl for tpl, count in collections.Counter(all_assigned + unknown_keys).items() if count > 1]
    if duplicates:
        raise SystemExit(f"duplicate key assignments: {duplicates}")

    handbook_key_items = {item["Id"] for item in handbook["Items"] if item["ParentId"] in keys_subtree}
    covered = set(all_assigned) | set(unknown_keys)
    missing = handbook_key_items - covered
    extra = covered - handbook_key_items
    if missing or extra:
        raise SystemExit(f"keys coverage mismatch: missing={sorted(missing)} extra={sorted(extra)}")

    # ---- build output ----
    maps = []
    for index, definition in enumerate(MAP_DEFINITIONS):
        map_id = definition["id"]
        tpls = map_keys.get(map_id, [])
        if not tpls:
            print(f"warning: map {map_id} has no keys and is skipped", file=sys.stderr)
            continue
        entry = {
            "id": map_id,
            "categoryId": definition["categoryId"],
            "order": str(120030 + index * 10),
            "icon": map_icons.get(map_id, ""),
            "localeKeys": definition["localeKeys"],
        }
        if "names" in definition:
            entry["names"] = definition["names"]
        entry["ragfairLevelToTrade"] = map_levels.get(map_id, 0)
        entry["keys"] = tpls
        maps.append(entry)

    unknown_entry = {
        "id": UNKNOWN_DEFINITION["id"],
        "categoryId": UNKNOWN_DEFINITION["categoryId"],
        "order": str(120030 + len(MAP_DEFINITIONS) * 10),
        "icon": mechanical_root.get("Icon", ""),
        "names": UNKNOWN_DEFINITION["names"],
        "ragfairLevelToTrade": max(
            int(mechanical_root.get("RagfairLevelToTrade") or 0),
            int(electronic_root.get("RagfairLevelToTrade") or 0),
        ),
        "keys": unknown_keys,
    }
    maps.append(unknown_entry)

    output_data = {
        "_description": (
            "Maps used to re-group keys and keycards in the handbook (and therefore the flea market). "
            "Move an item id between two 'keys' arrays to reclassify it. 'localeKeys' are looked up in each game "
            "locale to name the category; 'names' overrides that per language. 'categoryId' must stay stable - it "
            "identifies the handbook category. 'ragfairLevelToTrade' is the flea market level lock of the category "
            "(null/0 = no category lock)."
        ),
        "_generatedFor": args.spt_version,
        "maps": maps,
    }

    os.makedirs(os.path.dirname(os.path.abspath(output)), exist_ok=True)
    with open(output, "w", encoding="utf-8", newline="\n") as f:
        json.dump(output_data, f, ensure_ascii=False, indent=2)
        f.write("\n")

    print(f"wrote {output}")
    for entry in maps:
        print(f"  {entry['id']:<12} {len(entry['keys']):>3} keys  order={entry['order']} level={entry['ragfairLevelToTrade']} icon={entry['icon']}")
    print(f"total handbook keys: {len(covered)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
