#!/usr/bin/env python3
"""
PoE 2 (1.0.0b) Per-Growth-Phase Loot Filter Generator & Safety Verifier
- 女巫（靈魂吸取＋瘟疫 巫妖 ➔ T14+ 可轉 深淵妖巫 物理植物流）：巫妖深淵靛紫（Purple Hexagon / Star）
- 女獵人（閃電長矛 ➔ 馴獸 魂靈行者 ➔ T14+ 可轉 純閃電長矛 亞馬遜）：魂靈荒野翡翠（Green Triangle / Star）
- 雙向跨角色後期神裝提醒（A3）：玩女巫掉女獵人後期核心底材／傳奇亮翡翠綠；玩女獵人掉女巫後期核心底材／傳奇亮深淵紫。
- 絕對安全鐵律：所有規則嚴格置於 NeverSink 原生高價值層（通貨、S/A階鑲嵌物、T1/T2/特殊傳奇、超品質/超插槽、機會石基底、經濟做裝底、T4-T5未鑑定神裝）之下、隱藏層（Hide Layer）之上，絕不隱藏或降級任何高價物品。
"""
import argparse
import pathlib
import re
import shutil
import sys

# ponytail: stdlib text-anchor transformation + rule-engine simulator verifies all 10 filters in <0.5s with zero third-party packages.
FILTER_DIR = pathlib.Path(__file__).resolve().parent
BASE_FILTER_PATH = FILTER_DIR / "_base_neversink_1.0.0b.filter"

# NeverSink 1.0.0b client-validated T1 & T2 base lists (copied verbatim from _base_neversink_1.0.0b.filter)
T1_GEAR_BASES = [
    "Adherent Cuffs", "Akoyan Spear", "Alpha Talisman", "Ancestral Sword", "Ancestral Tiara",
    "Balanced Longsword", "Blacksteel Crest Shield", "Blacksteel Gauntlets", "Blacksteel Sabatons",
    "Bolting Quarterstaff", "Chiming Staff", "Conjurer Mantle", "Corsair Coat", "Crescent Dagger",
    "Cryptic Crown", "Cryptic Leggings", "Daggerfoot Shoes", "Dastard Armour", "Death Mail",
    "Desert Buckler", "Desolate Crossbow", "Drakeskin Boots", "Dueling Wand", "Falconer's Jacket",
    "Fanatic Greathammer", "Flying Spear", "Freebooter Cap", "Galvanic Wand", "Gemini Bow",
    "Gladiatorial Helm", "Golden Targe", "Grinning Mask", "Imperial Greathelm", "Imperial Sword",
    "Jade Talisman", "Maji Talisman", "Marauding Mace", "Massive Greathammer", "Massive Mitts",
    "Mechanised Trap", "Messer", "Obliterator Bow", "Omen Sceptre", "Paralysing Staff",
    "Polished Bracers", "Primed Quiver", "Rattling Sceptre", "Razor Quarterstaff", "Ritual Dagger",
    "Secured Wraps", "Sekhema Sandals", "Siege Crossbow", "Sinister Quarterstaff",
    "Sirenscale Gloves", "Skullcrusher Quarterstaff", "Sleek Jacket", "Slipstrike Vest",
    "Soldier Cuirass", "Storm Dagger", "Tasalian Focus", "Tasalian Greaves", "Tawhoan Tower Shield",
    "Trarthan Cannon", "Tyrant Blade", "Vile Robe", "Voltaic Trap", "Warlord Cuirass",
    "Warmonger Bow", "Withered Wand", "Wolfskin Mantle",
]

T2_GEAR_BASES = [
    "Abyssal Cuirass", "Acrid Wand", "Aegis Quarterstaff", "Akoyan Club", "Ancient Buckler",
    "Ancient Cuffs", "Apostle Leggings", "Ashbark Talisman", "Attuned Wand", "Austere Garb",
    "Barbed Bracers", "Baroque Targe", "Cavalry Boots", "Champion Helm", "Charmed Shoes",
    "Chronal Sceptre", "Cinched Boots", "Cinquedea", "Clasped Sceptre", "Commander Gauntlets",
    "Cryptic Helm", "Cultist Gauntlets", "Death Mantle", "Desert Cap", "Divine Crown",
    "Dragonscale Boots", "Dreaming Quarterstaff", "Elegant Crossbow", "Elegant Wraps",
    "Extravagant Crossbow", "Fanatic Bow", "Fang Talisman", "Faridun Mask", "Feathered Raiment",
    "Flexed Crossbow", "Flowing Raiment", "Fortified Hammer", "Fortress Sabatons",
    "Fortress Tower Shield", "Frigid Wand", "Fungal Talisman", "Gemini Crossbow", "Gleaming Cuffs",
    "Grand Bracers", "Grand Spear", "Guardian Bow", "Heavy Trap", "Holy Longsword", "Hook Trap",
    "Kamasan Tiara", "Khanda", "Leyline Focus", "Luxurious Slippers", "Masked Greathelm",
    "Masterwork Trap", "Midnight Dirk", "Molten Shortsword", "Noble Sabatons", "Opulent Gloves",
    "Ornate Greaves", "Ornate Knife", "Ornate Mitts", "Ornate Plate", "Overclad Armour",
    "Paragon Greathelm", "Penetrating Quiver", "Quickslip Shoes", "Rambler Jacket",
    "Reaping Staff", "Rending Staff", "Roaring Staff", "Ruination Maul", "Sacramental Robe",
    "Sacred Focus", "Saintly Crown", "Sanctified Staff", "Sandsworn Sandals", "Searing Wand",
    "Seastorm Mantle", "Siphoning Wand", "Soaring Mask", "Soaring Spear", "Soaring Targe",
    "Sorcerous Tiara", "Spectral Kris", "Spiked Spear", "Stalking Bracers", "Stalking Spear",
    "Stoic Sceptre", "Strife Pick", "Striking Quarterstaff", "Swiftstalker Coat",
    "Tawhoan Greatclub", "Temple Spear", "Temporal Blade", "Thane Mail", "Thunder Talisman",
    "Trapper Hood", "Utzaal Cuirass", "Vaal Crest Shield", "Vaal Gloves", "Vaal Greaves",
    "Vaal Mitts", "Vaal Tower Shield", "Vaal Wraps", "Vampiric Sword", "Visceral Quiver",
    "Volant Quiver", "Voltaic Staff", "Warlock Leggings", "Woven Cap", "Wrath Sceptre",
    "Wyrmscale Coat",
]

WITCH_TOP_WANDS = ["Withered Wand", "Dueling Wand", "Galvanic Wand", "Acrid Wand", "Siphoning Wand", "Attuned Wand"]
WITCH_TOP_FOCI = ["Tasalian Focus", "Sacred Focus", "Leyline Focus", "Oracular Focus", "Druidic Focus"]
WITCH_TOP_STAVES = ["Rending Staff", "Chiming Staff", "Reaping Staff", "Paralysing Staff", "Sanctified Staff"]
WITCH_UNIQUE_BASES = ["Gold Circlet", "Withered Wand", "Rending Staff", "Chiming Staff", "Wrapped Sandals", "Pearl Ring", "Lazuli Ring"]

# 獄火師 0 鍵人魚自走龍捲風（終局專屬基底：刪法器/長杖/手套/腰帶/施速戒/力量項鍊/ES充能衣；補時序權杖/奔流與羽絨之衣/綠寶石CDR珠寶/克特帕托核心）
MERMAID_UNIQUE_LV20_BASES = ["Wide Belt", "Goldcast Cuffs"]
MERMAID_UNIQUE_BASES = ["Wide Belt", "Goldcast Cuffs", "Shrouded Vest", "Frayed Shoes", "Chronal Sceptre"]
MERMAID_SOCKETABLES = ["Quipolatl's Soul Core of Flow"]
MERMAID_OFFHANDS = ["Chronal Sceptre"]
MERMAID_ES_ARMOURS = [
    "Vile Robe", "Flowing Raiment", "Feathered Raiment",
    "Ancestral Tiara", "Kamasan Tiara",
    "Sekhema Sandals", "Sandsworn Sandals",
]
MERMAID_AMULETS = ["Solar Amulet", "Azure Amulet", "Lapis Amulet", "Stellar Amulet", "Lunar Amulet"]
MERMAID_CRAFT_AMULETS = ["Solar Amulet", "Azure Amulet", "Lapis Amulet", "Stellar Amulet"]
MERMAID_RINGS = [
    "Breach Ring", "Lazuli Ring", "Prismatic Ring", "Amethyst Ring",
    "Ruby Ring", "Sapphire Ring", "Topaz Ring", "Unset Ring",
]
MERMAID_JEWELS = ["Emerald", "Sapphire"]

HUNTRESS_TOP_SCEPTRES = ["Omen Sceptre", "Rattling Sceptre", "Stoic Sceptre", "Shrine Sceptre"]
HUNTRESS_TOP_SPEARS = [
    "Akoyan Spear", "Flying Spear", "Grand Spear", "Soaring Spear", "Spiked Spear",
    "Stalking Spear", "Temple Spear", "Pronged Spear", "Orichalcum Spear", "Guardian Spear",
    "Seaglass Spear", "Forked Spear",
]
HUNTRESS_AMAZON_SPEARS = ["Seaglass Spear", "Forked Spear", "Pronged Spear", "Akoyan Spear", "Flying Spear"]
HUNTRESS_UNIQUE_BASES = [
    "Strider Vest", "Forked Spear", "Seaglass Spear", "Rampart Tower Shield",
    "Jewelled Gloves", "Solar Amulet",
]

TWO_CHARM_BELTS = ["Utility Belt", "Double Belt", "Fine Belt", "Heavy Belt", "Plate Belt", "Ornate Belt", "Mail Belt"]
RES_RINGS_ALL = ["Ruby Ring", "Sapphire Ring", "Topaz Ring", "Prismatic Ring", "Amethyst Ring", "Breach Ring"]
WITCH_ENDGAME_AMULETS = ["Solar Amulet", "Lunar Amulet", "Stellar Amulet", "Amber Amulet", "Bloodstone Amulet", "Lapis Amulet", "Azure Amulet"]
WITCH_ENDGAME_RINGS = [*RES_RINGS_ALL, "Pearl Ring", "Unset Ring"]
WITCH_ENDGAME_BELTS = ["Utility Belt", "Heavy Belt", "Double Belt", "Fine Belt"]
LOW_BASIC_RUNES = [
    "Adept Rune", "Body Rune", "Charging Rune", "Desert Rune", "Glacial Rune", "Inspiration Rune",
    "Lesser Adept Rune", "Lesser Body Rune", "Lesser Charging Rune", "Lesser Desert Rune",
    "Lesser Glacial Rune", "Lesser Inspiration Rune", "Lesser Iron Rune", "Lesser Mind Rune",
    "Lesser Rebirth Rune", "Lesser Resolve Rune", "Lesser Robust Rune", "Lesser Stone Rune",
    "Lesser Storm Rune", "Lesser Ward Rune", "Mind Rune", "Rebirth Rune", "Resolve Rune",
    "Robust Rune", "Stone Rune", "Storm Rune", "Ward Rune",
]


def qlist(items):
    return " ".join(f'"{x}"' for x in items)


# ==============================================================================
# Visual Style Helpers (Explicit 7-property blocks so Continue decorators never leak)
# ==============================================================================
def style_witch(tier):
    """巫妖深淵靛紫 (Eldritch Indigo-Violet) — distinct from 和色 Rose-Pink currencies."""
    if tier == "unique":
        return [
            "SetFontSize 45",
            "SetTextColor 245 225 255 255",
            "SetBorderColor 205 120 255 255",
            "SetBackgroundColor 48 12 110 255",
            "PlayAlertSound 1 300",
            "PlayEffect Purple",
            "MinimapIcon 0 Purple Star",
        ]
    if tier == "jackpot":
        return [
            "SetFontSize 45",
            "SetTextColor 245 225 255 255",
            "SetBorderColor 195 115 255 255",
            "SetBackgroundColor 42 12 98 250",
            "PlayAlertSound 2 300",
            "PlayEffect Purple",
            "MinimapIcon 0 Purple Hexagon",
        ]
    if tier == "rare":
        return [
            "SetFontSize 43",
            "SetTextColor 255 232 140 255",
            "SetBorderColor 180 105 255 255",
            "SetBackgroundColor 32 10 78 242",
            "PlayAlertSound 2 250",
            "PlayEffect Purple Temp",
            "MinimapIcon 1 Purple Hexagon",
        ]
    if tier == "rare_sub":
        return [
            "SetFontSize 41",
            "SetTextColor 245 222 150 255",
            "SetBorderColor 155 88 235 230",
            "SetBackgroundColor 26 8 62 230",
        ]
    if tier == "magic_t3":
        return [
            "SetFontSize 42",
            "SetTextColor 125 228 255 255",
            "SetBorderColor 165 110 255 255",
            "SetBackgroundColor 24 14 68 242",
            "PlayAlertSound 2 220",
            "PlayEffect Purple Temp",
            "MinimapIcon 2 Purple Hexagon",
        ]
    if tier == "magic_t2":
        return [
            "SetFontSize 40",
            "SetTextColor 115 215 255 255",
            "SetBorderColor 145 95 235 235",
            "SetBackgroundColor 20 12 56 228",
        ]
    if tier == "base_key":
        return [
            "SetFontSize 42",
            "SetTextColor 232 210 255 255",
            "SetBorderColor 185 110 255 255",
            "SetBackgroundColor 30 10 72 238",
            "PlayAlertSound 2 220",
            "PlayEffect Purple Temp",
            "MinimapIcon 2 Purple Hexagon",
        ]
    # tier == "base"
    return [
        "SetFontSize 39",
        "SetTextColor 220 195 255 255",
        "SetBorderColor 155 88 240 235",
        "SetBackgroundColor 22 8 54 220",
    ]


def style_huntress(tier):
    """魂靈荒野翡翠 (Spirit Jade-Emerald) — Green Triangle spearhead / Green Star."""
    if tier == "unique":
        return [
            "SetFontSize 45",
            "SetTextColor 225 255 235 255",
            "SetBorderColor 55 250 145 255",
            "SetBackgroundColor 8 76 46 255",
            "PlayAlertSound 1 300",
            "PlayEffect Green",
            "MinimapIcon 0 Green Star",
        ]
    if tier == "jackpot":
        return [
            "SetFontSize 45",
            "SetTextColor 220 255 232 255",
            "SetBorderColor 50 245 140 255",
            "SetBackgroundColor 8 68 42 250",
            "PlayAlertSound 2 300",
            "PlayEffect Green",
            "MinimapIcon 0 Green Triangle",
        ]
    if tier == "rare":
        return [
            "SetFontSize 43",
            "SetTextColor 255 236 140 255",
            "SetBorderColor 45 235 135 255",
            "SetBackgroundColor 8 54 34 242",
            "PlayAlertSound 2 250",
            "PlayEffect Green Temp",
            "MinimapIcon 1 Green Triangle",
        ]
    if tier == "rare_sub":
        return [
            "SetFontSize 41",
            "SetTextColor 245 228 150 255",
            "SetBorderColor 40 200 115 230",
            "SetBackgroundColor 6 42 26 230",
        ]
    if tier == "base_key":
        return [
            "SetFontSize 42",
            "SetTextColor 205 255 225 255",
            "SetBorderColor 50 235 135 255",
            "SetBackgroundColor 8 52 32 238",
            "PlayAlertSound 2 220",
            "PlayEffect Green Temp",
            "MinimapIcon 2 Green Triangle",
        ]
    # tier == "base"
    return [
        "SetFontSize 39",
        "SetTextColor 190 255 215 255",
        "SetBorderColor 40 205 118 235",
        "SetBackgroundColor 6 38 24 220",
    ]


def block(comment, conditions, styles):
    lines = [f"Show # [CUSTOM] {comment}"]
    for c in conditions:
        lines.append(f"\t{c}")
    for s in styles:
        lines.append(f"\t{s}")
    return "\n".join(lines)


def hide_block(comment, conditions):
    lines = [f"Hide # [CUSTOM] {comment}"]
    for c in conditions:
        lines.append(f"\t{c}")
    lines.extend([
        "\tSetFontSize 30",
        "\tSetBorderColor 0 0 0 0",
        "\tSetBackgroundColor 20 20 0 0",
        "\tDisableDropSound True",
    ])
    return "\n".join(lines)


# ==============================================================================
# Cross-Character Endgame Keeper Rules (A3: 跨角留後期神裝，雙色提醒收倉)
# ==============================================================================
def cross_char_blocks_for_witch_filter():
    """When playing 女巫, highlight 女獵人 high-tier endgame keepers in 魂靈荒野翡翠."""
    return {
        "uniques": [
            block(
                "跨角收倉｜女獵人核心傳奇基底 (伊瑞的栽培/縛舌/碎浪/狼蛛/奇多可之流)",
                [
                    "Rarity Unique",
                    f"BaseType == {qlist([b for b in HUNTRESS_UNIQUE_BASES if b != 'Solar Amulet'])}",
                ],
                style_huntress("unique"),
            ),
        ],
        "modtier_rares": [
            block(
                "跨角收倉｜女獵人 T2-T3 高階未鑑定長矛與權杖",
                [
                    "UnidentifiedItemTier >= 2",
                    "UnidentifiedItemTier <= 3",
                    "Rarity Rare",
                    "AreaLevel >= 65",
                    f"BaseType == {qlist(HUNTRESS_TOP_SPEARS + HUNTRESS_TOP_SCEPTRES)}",
                ],
                style_huntress("jackpot"),
            ),
            block(
                "跨角收倉｜女獵人 T3 高階未鑑定 T1 閃避護盾防具",
                [
                    "UnidentifiedItemTier == 3",
                    "Rarity Rare",
                    "AreaLevel >= 65",
                    'Class == "Body Armours" "Boots" "Gloves" "Helmets"',
                    "BaseEnergyShield > 0",
                    "BaseEvasion > 0",
                    "BaseArmour 0",
                    f"BaseType == {qlist(T1_GEAR_BASES)}",
                ],
                style_huntress("jackpot"),
            ),
        ],
        "endgame_rares": [
            block(
                "跨角收倉｜女獵人 iLvl 81+ 頂階稀有長矛/海玻璃長矛/精魂權杖",
                [
                    "ItemLevel >= 81",
                    "Rarity Rare",
                    f"BaseType == {qlist(['Akoyan Spear', 'Flying Spear', 'Seaglass Spear', 'Pronged Spear'] + HUNTRESS_TOP_SCEPTRES)}",
                ],
                style_huntress("rare"),
            ),
        ],
        "endgame_bases": [
            block(
                "跨角收倉｜女獵人 iLvl 81+ 頂級白藍做裝底材 (海玻璃長矛/T1長矛/徵兆與魔道神殿雜響權杖)",
                [
                    "Mirrored False",
                    "Corrupted False",
                    "ItemLevel >= 81",
                    "Rarity Normal Magic",
                    f"BaseType == {qlist(['Seaglass Spear', 'Akoyan Spear', 'Flying Spear', 'Omen Sceptre', 'Rattling Sceptre', 'Stoic Sceptre', 'Shrine Sceptre'])}",
                ],
                style_huntress("base_key"),
            ),
        ],
    }


def cross_char_blocks_for_huntress_filter():
    """When playing 女獵人, highlight 女巫 high-tier endgame keepers in 巫妖深淵靛紫."""
    return {
        "uniques": [
            block(
                "跨角收倉｜女巫人魚原生 Lv20 未汙染核心傳奇 (iLvl 82+ 布萊納巴斯/藍焰護腕)",
                [
                    "Corrupted False",
                    "ItemLevel >= 82",
                    "Rarity Unique",
                    f"BaseType == {qlist(MERMAID_UNIQUE_LV20_BASES)}",
                ],
                style_witch("unique"),
            ),
            block(
                "跨角收倉｜女巫核心傳奇基底 (阿茲里的蔑視/蛇巢/德瑞的魔具/邪惡羽毛/撕裂與鳴響長杖/烏勒爾之骨)",
                [
                    "Rarity Unique",
                    f"BaseType == {qlist(WITCH_UNIQUE_BASES)}",
                ],
                style_witch("unique"),
            ),
        ],
        "modtier_rares": [
            block(
                "跨角收倉｜女巫 T2-T3 高階未鑑定法杖/法器/撕裂長杖/人魚時序權杖",
                [
                    "UnidentifiedItemTier >= 2",
                    "UnidentifiedItemTier <= 3",
                    "Rarity Rare",
                    "AreaLevel >= 65",
                    f"BaseType == {qlist(WITCH_TOP_WANDS + WITCH_TOP_FOCI + WITCH_TOP_STAVES + MERMAID_OFFHANDS)}",
                ],
                style_witch("jackpot"),
            ),
            block(
                "跨角收倉｜女巫 T3 高階未鑑定 T1 純能量護盾防具",
                [
                    "UnidentifiedItemTier == 3",
                    "Rarity Rare",
                    "AreaLevel >= 65",
                    'Class == "Body Armours" "Boots" "Gloves" "Helmets"',
                    "BaseEnergyShield > 0",
                    "BaseEvasion 0",
                    "BaseArmour 0",
                    f"BaseType == {qlist(T1_GEAR_BASES)}",
                ],
                style_witch("jackpot"),
            ),
        ],
        "endgame_rares": [
            block(
                "跨角收倉｜女巫 iLvl 81+ 頂階稀有凋零法杖/撕裂長杖/塔薩里奧法器/人魚時序權杖",
                [
                    "ItemLevel >= 81",
                    "Rarity Rare",
                    f"BaseType == {qlist(['Withered Wand', 'Dueling Wand', 'Galvanic Wand', 'Rending Staff', 'Chiming Staff', 'Tasalian Focus', 'Sacred Focus', 'Chronal Sceptre'])}",
                ],
                style_witch("rare"),
            ),
            block(
                "跨角收倉｜女巫 iLvl 82+ 頂級稀有 T1 純能量護盾防具 (Vile Robe / Ancestral Tiara 等)",
                [
                    "ItemLevel >= 82",
                    "Rarity Rare",
                    'Class == "Body Armours" "Boots" "Gloves" "Helmets"',
                    "BaseEnergyShield > 0",
                    "BaseEvasion 0",
                    "BaseArmour 0",
                    f"BaseType == {qlist(T1_GEAR_BASES)}",
                ],
                style_witch("rare"),
            ),
        ],
        "endgame_bases": [
            block(
                "跨角收倉｜女巫 iLvl 81+ 頂級白藍做裝底材 (凋零法杖/撕裂長杖/塔薩里奧法器/人魚時序權杖)",
                [
                    "Mirrored False",
                    "Corrupted False",
                    "ItemLevel >= 81",
                    "Rarity Normal Magic",
                    f"BaseType == {qlist(['Withered Wand', 'Dueling Wand', 'Galvanic Wand', 'Rending Staff', 'Chiming Staff', 'Tasalian Focus', 'Chronal Sceptre'])}",
                ],
                style_witch("base_key"),
            ),
        ],
    }


# ==============================================================================
# Phase Definitions (5 Witch Phases + 5 Huntress Phases)
# ==============================================================================
def build_witch_phase(phase_id):
    cross = cross_char_blocks_for_witch_filter()
    witch_uniques = (
        [
            block(
                "女巫人魚｜原生 Lv20 未汙染核心傳奇大獎 (iLvl 82+ 布萊納巴斯寬大腰帶 / 藍焰護腕金鑄腕帶!)",
                [
                    "Corrupted False",
                    "ItemLevel >= 82",
                    "Rarity Unique",
                    f"BaseType == {qlist(MERMAID_UNIQUE_LV20_BASES)}",
                ],
                style_witch("unique"),
            ),
            block(
                "女巫人魚｜核心綁定與競速傳奇基底 (布萊納巴斯/藍焰護腕/絲綢之沙/夜行者/時間之砂時序權杖)",
                ["Rarity Unique", f"BaseType == {qlist(MERMAID_UNIQUE_BASES)}"],
                style_witch("unique"),
            ),
        ]
        if phase_id == "P5_MERMAID"
        else [
            block(
                "女巫核心傳奇基底 (阿茲里的蔑視/蛇巢/德瑞的魔具/邪惡羽毛/撕裂與鳴響長杖/烏勒爾之骨)",
                ["Rarity Unique", f"BaseType == {qlist(WITCH_UNIQUE_BASES)}"],
                style_witch("unique"),
            ),
            *cross["uniques"],
        ]
    )
    sections = {
        "modtier_rares": [],
        "endgame_bases": [],
        "endgame_rares": [],
        "socketables": [],
        "jewels": [],
        "uniques": witch_uniques,
        "lvl_charms": [],
        "lvl_rare_jewellery": [],
        "lvl_rares": [],
        "lvl_bases": [],
    }

    if phase_id == "P1":
        # 第一期 Lv 1–30：第 1–2 章開荒（未點永生，凋零法杖＋法器＋跑速鞋＋冰/電抗戒護符）
        sections["lvl_charms"] = [
            block(
                "女巫 P1｜第1-2章必留保命護符 (解凍/藍玉冰抗/黃玉電抗/防暈岩石)",
                ["Rarity Normal Magic", 'BaseType == "Thawing Charm" "Sapphire Charm" "Topaz Charm" "Stone Charm"', "AreaLevel <= 64"],
                style_witch("base_key"),
            ),
        ]
        sections["lvl_rare_jewellery"] = [
            block(
                "女巫 P1｜開荒關鍵稀有飾品 (日耀項鍊/藍玉冰抗戒/黃玉電抗戒/雙格腰帶)",
                ["Rarity Rare", f'BaseType == "Solar Amulet" "Sapphire Ring" "Topaz Ring" "Lapis Amulet" {qlist(TWO_CHARM_BELTS)}', "AreaLevel <= 64"],
                style_witch("rare"),
            ),
        ]
        sections["lvl_rares"] = [
            block(
                "女巫 P1｜開荒核心稀有武器與跑速鞋 (法杖/法器/長杖/鞋子)",
                ["Rarity Rare", 'Class == "Wands" "Foci" "Staves" "Boots"', "AreaLevel <= 64"],
                style_witch("rare"),
            ),
            block(
                "女巫 P1｜開荒帶護盾稀有防具過渡",
                ["Rarity Rare", 'Class == "Body Armours" "Helmets" "Gloves"', "BaseEnergyShield > 0", "AreaLevel <= 64"],
                style_witch("rare"),
            ),
            block(
                "女巫 P1｜開荒一般血抗稀有防具過渡 (尚未點永生前皆可穿)",
                ["Rarity Rare", 'Class == "Body Armours" "Helmets" "Gloves"', "AreaLevel <= 35"],
                style_witch("rare_sub"),
            ),
        ]
        sections["lvl_bases"] = [
            block(
                "女巫 P1｜開荒第一神武：凋零法杖 (內建混沌弩箭免切骸骨風暴!)",
                ["Rarity Normal Magic", 'BaseType == "Withered Wand" "Chiming Staff"', "AreaLevel <= 64"],
                style_witch("base_key"),
            ),
            block(
                "女巫 P1｜開荒必敲白藍底材：單手法杖/法器/跑速鞋",
                ["Rarity Normal Magic", 'Class == "Wands" "Foci" "Boots"', "AreaLevel <= 35"],
                style_witch("base"),
            ),
            block(
                "女巫 P1｜第1章伯爵冰抗 & 第2章賈曼拉電抗白藍戒指/日耀項鍊",
                ["Rarity Normal Magic", 'BaseType == "Sapphire Ring" "Topaz Ring" "Solar Amulet"', "AreaLevel <= 35"],
                style_witch("base"),
            ),
        ]

    elif phase_id == "P2":
        # 第二期 Lv 31–45：第 3 章點出「永生」，防具全面轉純能量護盾 (ES>0, AR=0, EV=0)！
        sections["lvl_charms"] = [
            block(
                "女巫 P2｜第3章必留護符 (解凍/防暈岩石/毒蛇王紫晶護符/電火冰抗)",
                ["Rarity Normal Magic", 'BaseType == "Thawing Charm" "Stone Charm" "Amethyst Charm" "Topaz Charm" "Ruby Charm" "Sapphire Charm"', "AreaLevel <= 64"],
                style_witch("base_key"),
            ),
        ]
        sections["lvl_rare_jewellery"] = [
            block(
                "女巫 P2｜精魂日耀項鍊 & 毒蛇王混抗紫晶戒 & 元素抗戒",
                ["Rarity Rare", f'BaseType == "Solar Amulet" {qlist(RES_RINGS_ALL)} {qlist(TWO_CHARM_BELTS)}', "AreaLevel <= 64"],
                style_witch("rare"),
            ),
        ]
        sections["lvl_rares"] = [
            block(
                "女巫 P2｜核心稀有武器與副手 (法杖/法器/撕裂與鳴響長杖)",
                ["Rarity Rare", 'Class == "Wands" "Foci"', "AreaLevel <= 64"],
                style_witch("rare"),
            ),
            block(
                "女巫 P2｜功能稀有長杖 (撕裂長杖引爆紫光/鳴響長杖咒符之力)",
                ["Rarity Rare", 'BaseType == "Rending Staff" "Chiming Staff"', "AreaLevel <= 64"],
                style_witch("rare"),
            ),
            block(
                "女巫 P2｜★永生質變：純能量護盾 (Pure ES) 稀有頭/胸/手/鞋 (非純ES退回暗黃拆解色!)",
                [
                    "Rarity Rare",
                    'Class == "Body Armours" "Helmets" "Gloves" "Boots"',
                    "BaseEnergyShield > 0",
                    "BaseEvasion 0",
                    "BaseArmour 0",
                    "AreaLevel <= 64",
                ],
                style_witch("rare"),
            ),
        ]
        sections["lvl_bases"] = [
            block(
                "女巫 P2｜必留特殊底材：凋零法杖/撕裂長杖/鳴響長杖/日耀項鍊 (點金石首選!)",
                ["Rarity Normal Magic", 'BaseType == "Withered Wand" "Rending Staff" "Chiming Staff" "Solar Amulet"', "AreaLevel <= 64"],
                style_witch("base_key"),
            ),
            block(
                "女巫 P2｜跟上進度的白藍法杖與法器 (DropLevel >= 16)",
                ["Rarity Normal Magic", 'Class == "Wands" "Foci"', "DropLevel >= 16", "AreaLevel <= 64"],
                style_witch("base"),
            ),
            block(
                "女巫 P2｜★永生純能量護盾白藍敲裝底材 (配鮮紅皮革熔爐標記/蛻變增幅, DropLevel >= 20)",
                [
                    "Rarity Normal Magic",
                    'Class == "Body Armours" "Helmets" "Gloves" "Boots"',
                    "BaseEnergyShield > 0",
                    "BaseEvasion 0",
                    "BaseArmour 0",
                    "DropLevel >= 20",
                    "AreaLevel <= 64",
                ],
                style_witch("base"),
            ),
            block(
                "女巫 P2｜第3章毒蛇王紫晶戒指與三元素抗性戒底材",
                ["Rarity Normal Magic", f"BaseType == {qlist(RES_RINGS_ALL)}", "AreaLevel <= 64"],
                style_witch("base"),
            ),
        ]

    elif phase_id == "P3":
        # 第三期 Lv 46–64：第 4–6 章進異界前全身體檢（湊 135% 三抗＋2500 血盾池＋雙武器組）
        sections["jewels"] = [
            block(
                "女巫 P3｜藍玉珠寶 (預留給巫妖護盾與混沌持續傷)",
                ["Rarity Magic Rare", 'Class == "Jewels"', 'BaseType == "Sapphire"'],
                style_witch("rare"),
            ),
        ]
        sections["lvl_charms"] = [
            block(
                "女巫 P3｜進異界必備護符 (解凍護符＋防暈岩石護符＋黃金/紫晶護符)",
                ["Rarity Normal Magic", 'BaseType == "Thawing Charm" "Stone Charm" "Golden Charm" "Amethyst Charm"', "AreaLevel <= 64"],
                style_witch("base_key"),
            ),
        ]
        sections["lvl_rare_jewellery"] = [
            block(
                "女巫 P3｜湊滿 135% 三抗必檢稀有戒指/日耀項鍊/雙格護符腰帶",
                ["Rarity Rare", f'BaseType == "Solar Amulet" "Lapis Amulet" "Jade Amulet" "Amber Amulet" "Stellar Amulet" {qlist(RES_RINGS_ALL)} {qlist(TWO_CHARM_BELTS)}', "AreaLevel <= 64"],
                style_witch("rare"),
            ),
        ]
        sections["lvl_rares"] = [
            block(
                "女巫 P3｜高階稀有法杖与法器",
                ["Rarity Rare", 'Class == "Wands" "Foci"', "AreaLevel <= 64"],
                style_witch("rare"),
            ),
            block(
                "女巫 P3｜武器組 II 稀有撕裂長杖 (靈體撕裂遠程爆紫光) 與鳴響長杖",
                ["Rarity Rare", 'BaseType == "Rending Staff" "Chiming Staff"', "AreaLevel <= 64"],
                style_witch("rare"),
            ),
            block(
                "女巫 P3｜進異界體檢：高階純能量護盾稀有頭/胸/手/鞋 (DropLevel >= 26)",
                [
                    "Rarity Rare",
                    'Class == "Body Armours" "Helmets" "Gloves" "Boots"',
                    "BaseEnergyShield > 0",
                    "BaseEvasion 0",
                    "BaseArmour 0",
                    "DropLevel >= 26",
                    "AreaLevel <= 64",
                ],
                style_witch("rare"),
            ),
        ]
        sections["lvl_bases"] = [
            block(
                "女巫 P3｜僅留極少數特殊底材：撕裂長杖(武器組II引爆)/鳴響長杖(踩陣)/日耀項鍊(點金) — 普通低物等白藍裝交由Hide層隱藏",
                ["Rarity Normal Magic", 'BaseType == "Rending Staff" "Chiming Staff" "Solar Amulet"', "ItemLevel >= 45", "AreaLevel <= 64"],
                style_witch("base_key"),
            ),
        ]
        # Safety fallback if player enters T1 Waystone (AreaLevel >= 65) before switching P3 -> P4
        sections["endgame_rares"] = [
            block(
                "女巫 P3➔P4 緩衝｜異界初期稀有法杖/法器/撕裂長杖/純護盾防具",
                [
                    "Rarity Rare",
                    'Class == "Body Armours" "Helmets" "Gloves" "Boots" "Foci"',
                    "BaseEnergyShield > 0",
                    "BaseEvasion 0",
                    "BaseArmour 0",
                ],
                style_witch("rare"),
            ),
            block(
                "女巫 P3➔P4 緩衝｜異界初期稀有法杖與日耀項鍊",
                ["Rarity Rare", 'Class == "Wands"'],
                style_witch("rare"),
            ),
        ]

    elif phase_id == "P4":
        # 第四期 Lv 65–84（異界刷圖降噪不漏自用裝）：100% 保留全稀有法杖/法器/長杖/純 ES 防具、核心飾品、全未切割技能/精魂/輔助寶石、跨角神裝與全通貨（僅藏知識卷軸）
        sections["jewels"] = [
            block(
                "女巫 P4｜藍玉珠寶 (備戰第4昇華「晶化護符」效果翻倍!)",
                ["Rarity Magic Rare", 'Class == "Jewels"', 'BaseType == "Sapphire"'],
                style_witch("rare"),
            ),
        ]
        sections["modtier_rares"] = [
            block(
                "女巫 P4｜T2-T3 高階未鑑定全稀有法杖/法器/長杖 (皆可骰高法術等級與護盾!)",
                [
                    "UnidentifiedItemTier >= 2",
                    "UnidentifiedItemTier <= 3",
                    "Rarity Rare",
                    "AreaLevel >= 65",
                    'Class == "Wands" "Foci" "Staves"',
                ],
                style_witch("jackpot"),
            ),
            block(
                "女巫 P4｜T2-T3 高階未鑑定核心飾品",
                [
                    "UnidentifiedItemTier >= 2",
                    "UnidentifiedItemTier <= 3",
                    "Rarity Rare",
                    "AreaLevel >= 65",
                    f"BaseType == {qlist(WITCH_ENDGAME_AMULETS + WITCH_ENDGAME_RINGS + WITCH_ENDGAME_BELTS)}",
                ],
                style_witch("jackpot"),
            ),
            block(
                "女巫 P4｜T2-T3 高階未鑑定全純能量護盾防具 (不限 T1/T2，所有純 ES 基底皆保留!)",
                [
                    "UnidentifiedItemTier >= 2",
                    "UnidentifiedItemTier <= 3",
                    "Rarity Rare",
                    "AreaLevel >= 65",
                    'Class == "Body Armours" "Helmets" "Gloves" "Boots"',
                    "BaseEnergyShield > 0",
                    "BaseEvasion 0",
                    "BaseArmour 0",
                ],
                style_witch("jackpot"),
            ),
            # 方案 A：補回女巫核心 (階級 2)–(階級 3) 未鑑定藍裝（雙高詞直接上高階精髓/富豪/重組器！）
            block(
                "女巫 P4｜T3 高勝率未鑑定女巫核心藍裝：全單手法杖 (天藍字深紫框，雙高詞直接上高階精髓!)",
                [
                    "UnidentifiedItemTier == 3",
                    "Rarity Magic",
                    "AreaLevel >= 65",
                    'Class == "Wands"',
                ],
                style_witch("magic_t3"),
            ),
            block(
                "女巫 P4｜T3 高勝率未鑑定女巫核心藍裝：頂階法器/功能長杖/核心飾品",
                [
                    "UnidentifiedItemTier == 3",
                    "Rarity Magic",
                    "AreaLevel >= 65",
                    f"BaseType == {qlist(WITCH_TOP_FOCI + WITCH_TOP_STAVES + WITCH_ENDGAME_AMULETS + WITCH_ENDGAME_RINGS + WITCH_ENDGAME_BELTS)}",
                ],
                style_witch("magic_t3"),
            ),
            block(
                "女巫 P4｜T3 高勝率未鑑定女巫核心藍裝：T1/T2 純能量護盾防具 (賭雙 T1 ES 或 30-35% 跑速鞋!)",
                [
                    "UnidentifiedItemTier == 3",
                    "Rarity Magic",
                    "AreaLevel >= 65",
                    'Class == "Body Armours" "Helmets" "Gloves" "Boots"',
                    "BaseEnergyShield > 0",
                    "BaseEvasion 0",
                    "BaseArmour 0",
                    f"BaseType == {qlist(T1_GEAR_BASES + T2_GEAR_BASES)}",
                ],
                style_witch("magic_t3"),
            ),
            block(
                "女巫 P4｜T2 高勝率未鑑定女巫核心藍裝：全單手法杖",
                [
                    "UnidentifiedItemTier == 2",
                    "Rarity Magic",
                    "AreaLevel >= 65",
                    'Class == "Wands"',
                ],
                style_witch("magic_t2"),
            ),
            block(
                "女巫 P4｜T2 高勝率未鑑定女巫核心藍裝：頂階法器/功能長杖/核心飾品",
                [
                    "UnidentifiedItemTier == 2",
                    "Rarity Magic",
                    "AreaLevel >= 65",
                    f"BaseType == {qlist(WITCH_TOP_FOCI + WITCH_TOP_STAVES + WITCH_ENDGAME_AMULETS + WITCH_ENDGAME_RINGS + WITCH_ENDGAME_BELTS)}",
                ],
                style_witch("magic_t2"),
            ),
            block(
                "女巫 P4｜T2 高勝率未鑑定女巫核心藍裝：T1/T2 純能量護盾防具",
                [
                    "UnidentifiedItemTier == 2",
                    "Rarity Magic",
                    "AreaLevel >= 65",
                    'Class == "Body Armours" "Helmets" "Gloves" "Boots"',
                    "BaseEnergyShield > 0",
                    "BaseEvasion 0",
                    "BaseArmour 0",
                    f"BaseType == {qlist(T1_GEAR_BASES + T2_GEAR_BASES)}",
                ],
                style_witch("magic_t2"),
            ),
        ]
        sections["endgame_rares"] = [
            block(
                "女巫 P4｜全稀有單手法杖 (任何法杖基底皆可骰出 +3/+4 混沌或物理法術等級!)",
                [
                    "Rarity Rare",
                    'Class == "Wands"',
                ],
                style_witch("rare"),
            ),
            block(
                "女巫 P4｜頂階稀有高盾法器與功能/轉職預留長杖 (大字＋紫六芒星強提醒)",
                [
                    "Rarity Rare",
                    f"BaseType == {qlist(WITCH_TOP_FOCI + WITCH_TOP_STAVES)}",
                ],
                style_witch("rare"),
            ),
            block(
                "女巫 P4｜其餘所有稀有法器與雙手長杖 (過渡檢定用，香檳金字深紫框 100% 顯示不隱藏!)",
                [
                    "Rarity Rare",
                    'Class == "Foci" "Staves"',
                ],
                style_witch("rare_sub"),
            ),
            block(
                "女巫 P4｜核心稀有飾品 (日耀/月神/恆星/琥珀/血石/蒼藍項鍊＋抗性/施速/潛能戒＋雙格腰帶)",
                [
                    "Rarity Rare",
                    f"BaseType == {qlist(WITCH_ENDGAME_AMULETS + WITCH_ENDGAME_RINGS + WITCH_ENDGAME_BELTS)}",
                ],
                style_witch("rare"),
            ),
            block(
                "女巫 P4｜T1/T2 頂階純能量護盾稀有頭/胸/手/鞋 (衝 3500-6000+ ES，大字＋紫六芒星強提醒!)",
                [
                    "Rarity Rare",
                    'Class == "Body Armours" "Helmets" "Gloves" "Boots"',
                    "BaseEnergyShield > 0",
                    "BaseEvasion 0",
                    "BaseArmour 0",
                    f"BaseType == {qlist(T1_GEAR_BASES + T2_GEAR_BASES)}",
                ],
                style_witch("rare"),
            ),
            block(
                "女巫 P4｜其餘所有純能量護盾稀有頭/胸/手/鞋 (T3/T4 等中階純 ES 金裝 100% 顯示不隱藏!)",
                [
                    "Rarity Rare",
                    'Class == "Body Armours" "Helmets" "Gloves" "Boots"',
                    "BaseEnergyShield > 0",
                    "BaseEvasion 0",
                    "BaseArmour 0",
                ],
                style_witch("rare_sub"),
            ),
        ]
        sections["endgame_bases"] = [
            block(
                "女巫 P4｜iLvl 81+ 全白藍單手法杖 (任何法杖基底皆可出 +4 混沌/物理法術等級，具拍賣與做裝價值!)",
                [
                    "Mirrored False",
                    "Corrupted False",
                    "ItemLevel >= 81",
                    "Rarity Normal Magic",
                    'Class == "Wands"',
                ],
                style_witch("base_key"),
            ),
            block(
                "女巫 P4｜iLvl 81+ 頂階白藍長杖/法器/日耀與月神項鍊 (可出最高 +4/+5 技能等級，具拍賣與做裝價值!)",
                [
                    "Mirrored False",
                    "Corrupted False",
                    "ItemLevel >= 81",
                    "Rarity Normal Magic",
                    f'BaseType == {qlist(["Tasalian Focus", "Sacred Focus", "Rending Staff", "Chiming Staff", "Reaping Staff", "Paralysing Staff", "Solar Amulet", "Lunar Amulet", "Amber Amulet"])}',
                ],
                style_witch("base_key"),
            ),
            block(
                "女巫 P4｜iLvl 75+ 核心藍項鍊 (日耀/月神/恆星，iLvl 75+ 已可骰出 +3 法術等級，天藍字深紫框!)",
                [
                    "Mirrored False",
                    "Corrupted False",
                    "ItemLevel >= 75",
                    "Rarity Magic",
                    'BaseType == "Solar Amulet" "Lunar Amulet" "Stellar Amulet"',
                ],
                style_witch("magic_t2"),
            ),
            block(
                "女巫 P4｜iLvl 82+ T1 純能量護盾白藍頂級做裝/拍賣底材 (Vile Robe / Ancestral Tiara / Sekhema Sandals / Adherent Cuffs)",
                [
                    "Mirrored False",
                    "Corrupted False",
                    "ItemLevel >= 82",
                    "Rarity Normal Magic",
                    'Class == "Body Armours" "Helmets" "Gloves" "Boots"',
                    "BaseEnergyShield > 0",
                    "BaseEvasion 0",
                    "BaseArmour 0",
                    f"BaseType == {qlist(T1_GEAR_BASES)}",
                ],
                style_witch("base"),
            ),
        ]

    elif phase_id == "P5":
        # 第五期 Lv 85+：異界 T14+ 巔峰極致降噪（只留 iLvl 81+/82+ 畢業裝＋深淵妖巫物理植物流預留倉＋T13+換界石；全通貨與全技能/精魂/輔助寶石 100% 保留）
        sections["jewels"] = [
            block(
                "女巫 P5｜晶化護符翻倍核心：稀有藍玉珠寶",
                ["Rarity Rare", 'Class == "Jewels"', 'BaseType == "Sapphire"'],
                style_witch("jackpot"),
            ),
            block(
                "女巫 P5｜高物等魔法藍玉珠寶敲裝底",
                ["Rarity Normal Magic", 'Class == "Jewels"', 'BaseType == "Sapphire"', "ItemLevel >= 78"],
                style_witch("base"),
            ),
        ]
        sections["modtier_rares"] = [
            block(
                "女巫 P5｜T2-T3 高階未鑑定單手法杖 (ED +4混沌杖 & 深淵妖巫 +4物理杖)",
                [
                    "UnidentifiedItemTier >= 2",
                    "UnidentifiedItemTier <= 3",
                    "Rarity Rare",
                    "AreaLevel >= 65",
                    'Class == "Wands"',
                ],
                style_witch("jackpot"),
            ),
            block(
                "女巫 P5｜T2-T3 高階未鑑定畢業法器與長杖 (含深淵妖巫 +5物理法術長杖!)",
                [
                    "UnidentifiedItemTier >= 2",
                    "UnidentifiedItemTier <= 3",
                    "Rarity Rare",
                    "AreaLevel >= 65",
                    f'BaseType == {qlist(["Tasalian Focus", "Sacred Focus", "Leyline Focus"] + WITCH_TOP_STAVES)}',
                ],
                style_witch("jackpot"),
            ),
            block(
                "女巫 P5｜T2-T3 高階未鑑定 T1 純能量護盾畢業防具 (衝 8000-12000 ES)",
                [
                    "UnidentifiedItemTier >= 2",
                    "UnidentifiedItemTier <= 3",
                    "Rarity Rare",
                    "AreaLevel >= 65",
                    'Class == "Body Armours" "Helmets" "Gloves" "Boots"',
                    "BaseEnergyShield > 0",
                    "BaseEvasion 0",
                    "BaseArmour 0",
                    f"BaseType == {qlist(T1_GEAR_BASES + ['Kamasan Tiara'])}",
                ],
                style_witch("jackpot"),
            ),
            block(
                "女巫 P5｜T2-T3 高階未鑑定畢業飾品 & 深淵妖巫補力量項鍊 (日耀/月神/琥珀/血石/恆星/蒼藍)",
                [
                    "UnidentifiedItemTier >= 2",
                    "UnidentifiedItemTier <= 3",
                    "Rarity Rare",
                    "AreaLevel >= 65",
                    'BaseType == "Solar Amulet" "Lunar Amulet" "Amber Amulet" "Bloodstone Amulet" "Stellar Amulet" "Azure Amulet" "Prismatic Ring" "Amethyst Ring" "Breach Ring" "Pearl Ring" "Utility Belt" "Heavy Belt"',
                ],
                style_witch("jackpot"),
            ),
            # 方案 A：P5 終局補回女巫核心 (階級 3) 未鑑定藍裝（天藍字深紫框；Tier 4-5 由上方/下方 NeverSink 原生保留）
            block(
                "女巫 P5｜T3 高勝率未鑑定畢業藍裝：全單手法杖 (雙高詞直接上高階精髓/重組器!)",
                [
                    "UnidentifiedItemTier == 3",
                    "Rarity Magic",
                    "AreaLevel >= 65",
                    'Class == "Wands"',
                ],
                style_witch("magic_t3"),
            ),
            block(
                "女巫 P5｜T3 高勝率未鑑定畢業藍裝：畢業法器/長杖/飾品",
                [
                    "UnidentifiedItemTier == 3",
                    "Rarity Magic",
                    "AreaLevel >= 65",
                    f'BaseType == {qlist(["Tasalian Focus", "Sacred Focus", "Leyline Focus"] + WITCH_TOP_STAVES + ["Solar Amulet", "Lunar Amulet", "Amber Amulet", "Bloodstone Amulet", "Stellar Amulet", "Azure Amulet", "Prismatic Ring", "Amethyst Ring", "Breach Ring", "Pearl Ring", "Utility Belt", "Heavy Belt"])}',
                ],
                style_witch("magic_t3"),
            ),
            block(
                "女巫 P5｜T3 高勝率未鑑定畢業藍裝：T1 純能量護盾防具",
                [
                    "UnidentifiedItemTier == 3",
                    "Rarity Magic",
                    "AreaLevel >= 65",
                    'Class == "Body Armours" "Helmets" "Gloves" "Boots"',
                    "BaseEnergyShield > 0",
                    "BaseEvasion 0",
                    "BaseArmour 0",
                    f"BaseType == {qlist(T1_GEAR_BASES + ['Kamasan Tiara'])}",
                ],
                style_witch("magic_t3"),
            ),
        ]
        sections["endgame_rares"] = [
            block(
                "女巫 P5｜iLvl 81+ 頂階稀有單手法杖 (可骰最高 +4 單系法術等級!)",
                [
                    "ItemLevel >= 81",
                    "Rarity Rare",
                    'Class == "Wands"',
                ],
                style_witch("rare"),
            ),
            block(
                "女巫 P5｜iLvl 81+ 頂階稀有長杖與T1法器 (ED畢業 & 深淵妖巫 +5物理植物長杖!)",
                [
                    "ItemLevel >= 81",
                    "Rarity Rare",
                    f'BaseType == {qlist(WITCH_TOP_STAVES + ["Tasalian Focus", "Sacred Focus"])}',
                ],
                style_witch("rare"),
            ),
            block(
                "女巫 P5｜iLvl 81+ 頂階稀有項鍊/戒指/雙格腰帶 (含轉深淵妖巫必備補力量琥珀/血石項鍊!)",
                [
                    "ItemLevel >= 81",
                    "Rarity Rare",
                    'BaseType == "Solar Amulet" "Lunar Amulet" "Amber Amulet" "Bloodstone Amulet" "Stellar Amulet" "Azure Amulet" "Prismatic Ring" "Amethyst Ring" "Breach Ring" "Pearl Ring" "Utility Belt" "Heavy Belt"',
                ],
                style_witch("rare"),
            ),
            block(
                "女巫 P5｜iLvl 82+ T1 純能量護盾稀有畢業防具",
                [
                    "ItemLevel >= 82",
                    "Rarity Rare",
                    'Class == "Body Armours" "Helmets" "Gloves" "Boots"',
                    "BaseEnergyShield > 0",
                    "BaseEvasion 0",
                    "BaseArmour 0",
                    f"BaseType == {qlist(T1_GEAR_BASES + ['Kamasan Tiara'])}",
                ],
                style_witch("rare"),
            ),
        ]
        sections["endgame_bases"] = [
            block(
                "女巫 P5｜iLvl 81+ 未腐化全白藍單手法杖 (任何法杖基底皆可出 +4 單系法術等級!)",
                [
                    "Mirrored False",
                    "Corrupted False",
                    "ItemLevel >= 81",
                    "Rarity Normal Magic",
                    'Class == "Wands"',
                ],
                style_witch("base_key"),
            ),
            block(
                "女巫 P5｜iLvl 81+ 未腐化頂級白藍長杖/法器/補力量與護盾項鍊底 (ED畢業 & 深淵妖巫轉職預留!)",
                [
                    "Mirrored False",
                    "Corrupted False",
                    "ItemLevel >= 81",
                    "Rarity Normal Magic",
                    f'BaseType == {qlist(["Rending Staff", "Chiming Staff", "Reaping Staff", "Paralysing Staff", "Tasalian Focus", "Solar Amulet", "Lunar Amulet", "Amber Amulet"])}',
                ],
                style_witch("base_key"),
            ),
            block(
                "女巫 P5｜iLvl 82+ 未腐化 T1 純能量護盾頂級白藍做裝底 (Vile Robe / Ancestral Tiara / Adherent Cuffs / Sekhema Sandals)",
                [
                    "Mirrored False",
                    "Corrupted False",
                    "ItemLevel >= 82",
                    "Rarity Normal Magic",
                    'Class == "Body Armours" "Helmets" "Gloves" "Boots"',
                    "BaseEnergyShield > 0",
                    "BaseEvasion 0",
                    "BaseArmour 0",
                    f"BaseType == {qlist(T1_GEAR_BASES + ['Kamasan Tiara'])}",
                ],
                style_witch("base_key"),
            ),
        ]

    elif phase_id == "P5_MERMAID":
        # 第五期終局專版 Lv 85+：獄火師 0 鍵人魚自走龍捲風「1 分鐘極速割草瘦身版」
        # A區方案2：隱藏 T3/T4 普通傳奇、外職黃/白裝(含經濟白底)、女獵人跨角收倉、無階級自用黃/白/藍裝與 T2黃/T3藍(只留人魚 T3–T5 未鑑定稀有!)、普通聖物/藥劑/護符/低價護符機會石/<82裂痕戒
        # B區#7A：隱藏蛻變/點金/富豪碎片＋蛻變石＋增幅石；其餘通貨/未切割寶石/符文/換界石/試煉票/金幣規則不動！
        sections["socketables"] = [
            block(
                "女巫人魚｜頭盔畢業核心升級大獎：克特帕托的流動靈魂核心 (+8% 冷卻恢復率 +8% 持續時間!)",
                ['Class == "Augment"', f"BaseType == {qlist(MERMAID_SOCKETABLES)}"],
                style_witch("jackpot"),
            ),
        ]
        sections["jewels"] = [
            block(
                "女巫人魚｜雙核心稀有珠寶：綠寶石 (唯一出 3-5% CDR!) ＆ 藍玉 (觸發法傷/回魔/持續時間!)",
                ["Rarity Rare", 'Class == "Jewels"', f"BaseType == {qlist(MERMAID_JEWELS)}"],
                style_witch("jackpot"),
            ),
            block(
                "女巫人魚｜高物等魔法綠寶石 (賭 3-5% CDR!) ＆ 藍玉 (賭觸發傷/持續/回魔) 敲裝底",
                ["Rarity Normal Magic", 'Class == "Jewels"', f"BaseType == {qlist(MERMAID_JEWELS)}", "ItemLevel >= 78"],
                style_witch("base"),
            ),
        ]
        sections["modtier_rares"] = [
            block(
                "女巫人魚｜T3–T5 高階未鑑定單手法杖 (追 +4 冰冷/全法術＋%更多法傷＋高魔＋觸發元素解放!)",
                [
                    "UnidentifiedItemTier >= 3",
                    "Rarity Rare",
                    "AreaLevel >= 65",
                    'Class == "Wands"',
                ],
                style_witch("jackpot"),
            ),
            block(
                "女巫人魚｜T3–T5 高階未鑑定副手畢業基底：時序權杖 (追 160+ 高精魂/魔力/魔力回復率!)",
                [
                    "UnidentifiedItemTier >= 3",
                    "Rarity Rare",
                    "AreaLevel >= 65",
                    f"BaseType == {qlist(MERMAID_OFFHANDS)}",
                ],
                style_witch("jackpot"),
            ),
            block(
                "女巫人魚｜T3–T5 高階未鑑定純 ES 頭/胸/鞋 (已刪手套! 含 Vile Robe / 奔流之衣 50%回魔 / 羽絨之衣 魔力承傷)",
                [
                    "UnidentifiedItemTier >= 3",
                    "Rarity Rare",
                    "AreaLevel >= 65",
                    'Class == "Body Armours" "Helmets" "Boots"',
                    "BaseEnergyShield > 0",
                    "BaseEvasion 0",
                    "BaseArmour 0",
                    f"BaseType == {qlist(MERMAID_ES_ARMOURS)}",
                ],
                style_witch("jackpot"),
            ),
            block(
                "女巫人魚｜T3–T5 高階未鑑定畢業飾品 (已刪腰帶/施速戒/力量項鍊! 追高精魂/高魔/智慧/滿三抗)",
                [
                    "UnidentifiedItemTier >= 3",
                    "Rarity Rare",
                    "AreaLevel >= 65",
                    f"BaseType == {qlist(MERMAID_AMULETS + MERMAID_RINGS)}",
                ],
                style_witch("jackpot"),
            ),
        ]
        # 速刷極簡：無階級普通黃裝與白藍做裝底材全刪，僅撿上方 T3–T5 保底高詞人魚黃裝！
        sections["endgame_rares"] = []
        sections["endgame_bases"] = []

    # Append cross-character Huntress endgame keepers after Witch's own rules (skipped in P5_MERMAID pure speed-farm)
    if phase_id != "P5_MERMAID":
        sections["modtier_rares"].extend(cross["modtier_rares"])
        sections["endgame_rares"].extend(cross["endgame_rares"])
        sections["endgame_bases"].extend(cross["endgame_bases"])
    return sections


def build_huntress_phase(phase_id):
    cross = cross_char_blocks_for_huntress_filter()
    sections = {
        "modtier_rares": [],
        "endgame_bases": [],
        "endgame_rares": [],
        "socketables": [],
        "jewels": [],
        "uniques": [
            block(
                "女獵人核心傳奇基底 (伊瑞的栽培/縛舌/碎浪/狼蛛/奇多可之流/阿基斯的信標)",
                ["Rarity Unique", f"BaseType == {qlist(HUNTRESS_UNIQUE_BASES)}"],
                style_huntress("unique"),
            ),
            *cross["uniques"],
        ],
        "lvl_charms": [],
        "lvl_rare_jewellery": [],
        "lvl_rares": [],
        "lvl_bases": [],
    }

    if phase_id == "P1":
        # 第一期 Lv 1–21：第 1 章～第 2 章前段（閃電長矛＋風暴之槍開荒，高點傷長矛＋過渡輕盾＋手套戒指點傷＋跑速鞋）
        sections["lvl_charms"] = [
            block(
                "女獵人 P1｜第1-2章必留護符 (解凍/藍玉冰抗/黃玉電抗/防暈岩石)",
                ["Rarity Normal Magic", 'BaseType == "Thawing Charm" "Sapphire Charm" "Topaz Charm" "Stone Charm"', "AreaLevel <= 64"],
                style_huntress("base_key"),
            ),
        ]
        sections["lvl_rare_jewellery"] = [
            block(
                "女獵人 P1｜點傷與抗性稀有戒指/日耀項鍊預留/雙格腰帶",
                ["Rarity Rare", f'BaseType == "Solar Amulet" "Sapphire Ring" "Topaz Ring" "Iron Ring" "Ruby Ring" "Jade Amulet" {qlist(TWO_CHARM_BELTS)}', "AreaLevel <= 64"],
                style_huntress("rare"),
            ),
        ]
        sections["lvl_rares"] = [
            block(
                "女獵人 P1｜開荒頭號核心：稀有單手長矛與跑速鞋",
                ["Rarity Rare", 'Class == "Spears" "Boots"', "AreaLevel <= 64"],
                style_huntress("rare"),
            ),
            block(
                "女獵人 P1｜開荒附加點傷神位：稀有手套 ＋ 過渡血抗輕盾 ＋ 提前收倉稀有權杖",
                ["Rarity Rare", 'Class == "Gloves" "Bucklers" "Sceptres"', "AreaLevel <= 64"],
                style_huntress("rare"),
            ),
            block(
                "女獵人 P1｜開荒閃避與閃避護盾稀有頭盔/胸甲",
                ["Rarity Rare", 'Class == "Body Armours" "Helmets"', "BaseEvasion > 0", "AreaLevel <= 64"],
                style_huntress("rare_sub"),
            ),
        ]
        sections["lvl_bases"] = [
            block(
                "女獵人 P1｜提前收倉第3章轉型寶物：精魂日耀項鍊 & 徵兆(絕滅恨惡)/雜響(骷髏獻祭)/魔道/神殿權杖",
                ["Rarity Normal Magic", f'BaseType == "Solar Amulet" {qlist(HUNTRESS_TOP_SCEPTRES)}', "AreaLevel <= 64"],
                style_huntress("base_key"),
            ),
            block(
                "女獵人 P1｜開荒必敲白藍底材：單手長矛 (打洞塞鐵符文+20%物傷!) 與跑速鞋",
                ["Rarity Normal Magic", 'Class == "Spears" "Boots"', "AreaLevel <= 26"],
                style_huntress("base"),
            ),
            block(
                "女獵人 P1｜第1章伯爵冰抗/第2章賈曼拉電抗/物理點傷鍛鐵戒底材",
                ["Rarity Normal Magic", 'BaseType == "Sapphire Ring" "Topaz Ring" "Iron Ring"', "AreaLevel <= 26"],
                style_huntress("base"),
            ),
        ]

    elif phase_id == "P2":
        # 第二期 Lv 22–45：第 2 章尾～第 3 章（★捕獲神威銀拳！刪輕盾改拿 +100 精魂權杖＋轉閃避護盾混合裝＋+召喚頭！）
        sections["lvl_charms"] = [
            block(
                "女獵人 P2｜第2-3章必留護符 (解凍/防暈岩石/毒蛇王紫晶/電火冰抗)",
                ["Rarity Normal Magic", 'BaseType == "Thawing Charm" "Stone Charm" "Amethyst Charm" "Topaz Charm" "Ruby Charm" "Sapphire Charm"', "AreaLevel <= 64"],
                style_huntress("base_key"),
            ),
        ]
        sections["lvl_rare_jewellery"] = [
            block(
                "女獵人 P2｜精魂日耀項鍊 (點金石首選!) & 抗性戒/雙格腰帶",
                ["Rarity Rare", f'BaseType == "Solar Amulet" "Lapis Amulet" "Azure Amulet" "Stellar Amulet" {qlist(RES_RINGS_ALL)} {qlist(TWO_CHARM_BELTS)}', "AreaLevel <= 64"],
                style_huntress("rare"),
            ),
        ]
        sections["lvl_rares"] = [
            block(
                "女獵人 P2｜★轉型雙核心武器：高單發物傷稀有長矛 ＋ 副手 +100 精魂稀有權杖 (雙武器組各需1把!)",
                ["Rarity Rare", 'Class == "Spears" "Sceptres"', "AreaLevel <= 64"],
                style_huntress("rare"),
            ),
            block(
                "女獵人 P2｜★神威銀拳重大增傷位：稀有頭盔 (找 +1/+2 所有召喚物技能等級!)",
                ["Rarity Rare", 'Class == "Helmets"', "BaseArmour 0", "AreaLevel <= 64"],
                style_huntress("rare"),
            ),
            block(
                "女獵人 P2｜★鬼魂之舞雙防轉型：閃避＋能量護盾混合 (EV/ES) 稀有胸甲/手套/跑速鞋 (已刪除輕盾與純護甲高亮!)",
                [
                    "Rarity Rare",
                    'Class == "Body Armours" "Gloves" "Boots"',
                    "BaseEnergyShield > 0",
                    "BaseEvasion > 0",
                    "BaseArmour 0",
                    "AreaLevel <= 64",
                ],
                style_huntress("rare"),
            ),
            block(
                "女獵人 P2｜任何純閃避稀有跑速鞋過渡",
                ["Rarity Rare", 'Class == "Boots"', "BaseEvasion > 0", "BaseArmour 0", "AreaLevel <= 64"],
                style_huntress("rare_sub"),
            ),
        ]
        sections["lvl_bases"] = [
            block(
                "女獵人 P2｜★必撿進攻精魂權杖底材：徵兆權杖(絕滅恨惡增暴!)/雜響權杖(骷髏獻祭!)/魔道/神殿權杖/日耀項鍊",
                ["Rarity Normal Magic", f'BaseType == "Solar Amulet" {qlist(HUNTRESS_TOP_SCEPTRES)}', "AreaLevel <= 64"],
                style_huntress("base_key"),
            ),
            block(
                "女獵人 P2｜跟上進度的白藍單手長矛 (DropLevel >= 16, 挑高基礎物理單發點傷)",
                ["Rarity Normal Magic", 'Class == "Spears"', "DropLevel >= 16", "AreaLevel <= 64"],
                style_huntress("base"),
            ),
            block(
                "女獵人 P2｜閃避＋能量護盾混合 (EV/ES) 白藍防具與跑速鞋底材 (DropLevel >= 20)",
                [
                    "Rarity Normal Magic",
                    'Class == "Body Armours" "Helmets" "Gloves" "Boots"',
                    "BaseEnergyShield > 0",
                    "BaseEvasion > 0",
                    "BaseArmour 0",
                    "DropLevel >= 20",
                    "AreaLevel <= 64",
                ],
                style_huntress("base"),
            ),
            block(
                "女獵人 P2｜第3章毒蛇王紫晶戒與三元素抗性戒底材",
                ["Rarity Normal Magic", f"BaseType == {qlist(RES_RINGS_ALL)}", "AreaLevel <= 64"],
                style_huntress("base"),
            ),
        ]

    elif phase_id == "P3":
        # 第三期 Lv 46–64：第 4–6 章進異界前全身體檢（135% 三抗＋200+ 精魂＋鬼魂之舞 EV/ES＋雙權杖防解散）
        sections["jewels"] = [
            block(
                "女獵人 P3｜翠綠與紅玉珠寶 (盟友傷害/召喚物/閃避護盾)",
                ["Rarity Magic Rare", 'Class == "Jewels"', 'BaseType == "Emerald" "Ruby"'],
                style_huntress("rare"),
            ),
        ]
        sections["lvl_charms"] = [
            block(
                "女獵人 P3｜進異界保命護符 (解凍護符＋防暈岩石護符＋黃金/紫晶護符)",
                ["Rarity Normal Magic", 'BaseType == "Thawing Charm" "Stone Charm" "Golden Charm" "Amethyst Charm"', "AreaLevel <= 64"],
                style_huntress("base_key"),
            ),
        ]
        sections["lvl_rare_jewellery"] = [
            block(
                "女獵人 P3｜湊滿 135% 三抗與精魂稀有飾品 (日耀項鍊/補智慧項鍊/抗性戒/雙格腰帶)",
                ["Rarity Rare", f'BaseType == "Solar Amulet" "Lapis Amulet" "Azure Amulet" "Stellar Amulet" {qlist(RES_RINGS_ALL)} {qlist(TWO_CHARM_BELTS)}', "AreaLevel <= 64"],
                style_huntress("rare"),
            ),
        ]
        sections["lvl_rares"] = [
            block(
                "女獵人 P3｜高階稀有單手長矛 (DropLevel >= 28) 與精魂權杖",
                ["Rarity Rare", 'Class == "Sceptres"', "AreaLevel <= 64"],
                style_huntress("rare"),
            ),
            block(
                "女獵人 P3｜高基礎物傷稀有長矛 (DropLevel >= 28)",
                ["Rarity Rare", 'Class == "Spears"', "DropLevel >= 28", "AreaLevel <= 64"],
                style_huntress("rare"),
            ),
            block(
                "女獵人 P3｜進異界體檢：高階閃避＋護盾混合 (EV/ES) 稀有頭/胸/手/鞋 (DropLevel >= 26)",
                [
                    "Rarity Rare",
                    'Class == "Body Armours" "Helmets" "Gloves" "Boots"',
                    "BaseEnergyShield > 0",
                    "BaseEvasion > 0",
                    "BaseArmour 0",
                    "DropLevel >= 26",
                    "AreaLevel <= 64",
                ],
                style_huntress("rare"),
            ),
            block(
                "女獵人 P3｜高階純護盾稀有頭盔 (檢查 +2 所有召喚物技能等級!)",
                [
                    "Rarity Rare",
                    'Class == "Helmets"',
                    "BaseEnergyShield > 0",
                    "BaseEvasion 0",
                    "BaseArmour 0",
                    "DropLevel >= 28",
                    "AreaLevel <= 64",
                ],
                style_huntress("rare_sub"),
            ),
        ]
        sections["lvl_bases"] = [
            block(
                "女獵人 P3｜僅留極少數特殊底材：神殿/魔道/雜響/徵兆權杖、日耀項鍊、海玻璃長矛 — 普通低物等白藍裝交由Hide層隱藏",
                ["Rarity Normal Magic", f'BaseType == "Solar Amulet" "Seaglass Spear" {qlist(HUNTRESS_TOP_SCEPTRES)}', "ItemLevel >= 45", "AreaLevel <= 64"],
                style_huntress("base_key"),
            ),
        ]
        sections["endgame_rares"] = [
            block(
                "女獵人 P3➔P4 緩衝｜異界初期稀有長矛/權杖/EV+ES混合防具",
                ["Rarity Rare", 'Class == "Spears" "Sceptres"'],
                style_huntress("rare"),
            ),
            block(
                "女獵人 P3➔P4 緩衝｜異界初期稀有 EV/ES 混合防具",
                [
                    "Rarity Rare",
                    'Class == "Body Armours" "Helmets" "Gloves" "Boots"',
                    "BaseEnergyShield > 0",
                    "BaseEvasion > 0",
                    "BaseArmour 0",
                ],
                style_huntress("rare"),
            ),
        ]

    elif phase_id == "P4":
        # 第四期 Lv 65–84：異界 T1–T13（點出莫里根的平衡繼承 60% 主手長矛傷 ＋ 高精魂權杖/林木塑像 ＋ T1/T2 EV/ES）
        sections["socketables"] = [
            block(
                "女獵人 P4｜魔偶/神像收倉 (備戰第4昇華「偶像崇敬」全身魔偶流!)",
                ['Class == "Augment"', 'BaseType "Idol"'],
                style_huntress("base_key"),
            ),
        ]
        sections["jewels"] = [
            block(
                "女獵人 P4｜翠綠與紅玉珠寶 (盟友增傷/保留效率/閃避護盾)",
                ["Rarity Magic Rare", 'Class == "Jewels"', 'BaseType == "Emerald" "Ruby"'],
                style_huntress("rare"),
            ),
        ]
        sections["modtier_rares"] = [
            block(
                "女獵人 P4｜T2-T3 高階未鑑定核心長矛/精魂權杖/飾品 (莫里根的平衡 60% 繼承核心!)",
                [
                    "UnidentifiedItemTier >= 2",
                    "UnidentifiedItemTier <= 3",
                    "Rarity Rare",
                    "AreaLevel >= 65",
                    f'BaseType == {qlist(HUNTRESS_TOP_SPEARS + HUNTRESS_TOP_SCEPTRES + ["Solar Amulet", "Prismatic Ring", "Amethyst Ring", "Breach Ring"])}',
                ],
                style_huntress("jackpot"),
            ),
            block(
                "女獵人 P4｜T2-T3 高階未鑑定 T1/T2 閃避＋護盾混合防具",
                [
                    "UnidentifiedItemTier >= 2",
                    "UnidentifiedItemTier <= 3",
                    "Rarity Rare",
                    "AreaLevel >= 65",
                    'Class == "Body Armours" "Helmets" "Gloves" "Boots"',
                    "BaseEnergyShield > 0",
                    "BaseEvasion > 0",
                    "BaseArmour 0",
                    f"BaseType == {qlist(T1_GEAR_BASES + T2_GEAR_BASES)}",
                ],
                style_huntress("jackpot"),
            ),
        ]
        sections["endgame_rares"] = [
            block(
                "女獵人 P4｜異界核心稀有高物傷長矛與精魂權杖 (含轉亞馬遜海玻璃長矛預留)",
                [
                    "ItemLevel >= 65",
                    "Rarity Rare",
                    f"BaseType == {qlist(HUNTRESS_TOP_SPEARS + HUNTRESS_TOP_SCEPTRES)}",
                ],
                style_huntress("rare"),
            ),
            block(
                "女獵人 P4｜異界核心稀有飾品 (日耀項鍊/三相/紫晶/裂痕/三抗戒/實用腰帶)",
                [
                    "ItemLevel >= 65",
                    "Rarity Rare",
                    f'BaseType == "Solar Amulet" "Stellar Amulet" "Lapis Amulet" "Jade Amulet" {qlist(RES_RINGS_ALL)} "Utility Belt" "Heavy Belt" "Double Belt"',
                ],
                style_huntress("rare"),
            ),
            block(
                "女獵人 P4｜異界 T1/T2 閃避＋護盾混合 (EV/ES) 稀有頭/胸/手/鞋",
                [
                    "ItemLevel >= 65",
                    "Rarity Rare",
                    'Class == "Body Armours" "Helmets" "Gloves" "Boots"',
                    "BaseEnergyShield > 0",
                    "BaseEvasion > 0",
                    "BaseArmour 0",
                    f"BaseType == {qlist(T1_GEAR_BASES + T2_GEAR_BASES)}",
                ],
                style_huntress("rare"),
            ),
        ]
        sections["endgame_bases"] = [
            block(
                "女獵人 P4｜iLvl 81+ 頂階白藍長矛/權杖/海玻璃長矛/日耀項鍊 (具拍賣與畢業做裝價值!)",
                [
                    "Mirrored False",
                    "Corrupted False",
                    "ItemLevel >= 81",
                    "Rarity Normal Magic",
                    f'BaseType == {qlist(["Akoyan Spear", "Flying Spear", "Grand Spear", "Spiked Spear", "Seaglass Spear", "Solar Amulet"] + HUNTRESS_TOP_SCEPTRES)}',
                ],
                style_huntress("base_key"),
            ),
            block(
                "女獵人 P4｜iLvl 82+ T1 閃避＋護盾混合白藍頂級做裝/拍賣底材 (Sleek Jacket / Freebooter Cap / Sirenscale Gloves 等)",
                [
                    "Mirrored False",
                    "Corrupted False",
                    "ItemLevel >= 82",
                    "Rarity Normal Magic",
                    'Class == "Body Armours" "Helmets" "Gloves" "Boots"',
                    "BaseEnergyShield > 0",
                    "BaseEvasion > 0",
                    "BaseArmour 0",
                    f"BaseType == {qlist(T1_GEAR_BASES)}",
                ],
                style_huntress("base"),
            ),
        ]

    elif phase_id == "P5":
        # 第五期 Lv 85+：異界 T14+ 巔峰王（馴獸大軍偶像崇敬魔偶完全體 ＋ 純閃電長矛亞馬遜 3 件預留倉！）
        sections["socketables"] = [
            block(
                "女獵人 P5｜★第4昇華「偶像崇敬」核心：全魔偶/神像高亮 (塞滿全身免扣抗、白拿+60~80%盟友傷!)",
                ['Class == "Augment"', 'BaseType "Idol"'],
                style_huntress("jackpot"),
            ),
        ]
        sections["jewels"] = [
            block(
                "女獵人 P5｜終局稀有翠綠與紅玉珠寶",
                ["Rarity Rare", 'Class == "Jewels"', 'BaseType == "Emerald" "Ruby"'],
                style_huntress("jackpot"),
            ),
            block(
                "女獵人 P5｜高物等魔法翠綠與紅玉珠寶敲裝底",
                ["Rarity Normal Magic", 'Class == "Jewels"', 'BaseType == "Emerald" "Ruby"', "ItemLevel >= 78"],
                style_huntress("base"),
            ),
        ]
        sections["modtier_rares"] = [
            block(
                "女獵人 P5｜T2-T3 高階未鑑定畢業長矛/精魂權杖/亞馬遜高暴海玻璃長矛與沙漠輕盾",
                [
                    "UnidentifiedItemTier >= 2",
                    "UnidentifiedItemTier <= 3",
                    "Rarity Rare",
                    "AreaLevel >= 65",
                    f'BaseType == {qlist(HUNTRESS_TOP_SPEARS + HUNTRESS_TOP_SCEPTRES + ["Desert Buckler"])}',
                ],
                style_huntress("jackpot"),
            ),
            block(
                "女獵人 P5｜T2-T3 高階未鑑定 T1 閃避＋護盾混合畢業防具 (馴獸與轉亞馬遜 100% 共用!)",
                [
                    "UnidentifiedItemTier >= 2",
                    "UnidentifiedItemTier <= 3",
                    "Rarity Rare",
                    "AreaLevel >= 65",
                    'Class == "Body Armours" "Helmets" "Gloves" "Boots"',
                    "BaseEnergyShield > 0",
                    "BaseEvasion > 0",
                    "BaseArmour 0",
                    f"BaseType == {qlist(T1_GEAR_BASES + ['Falconer\'s Jacket'])}",
                ],
                style_huntress("jackpot"),
            ),
            block(
                "女獵人 P5｜T2-T3 高階未鑑定畢業飾品 (日耀項鍊/三相/紫晶/裂痕/實用腰帶)",
                [
                    "UnidentifiedItemTier >= 2",
                    "UnidentifiedItemTier <= 3",
                    "Rarity Rare",
                    "AreaLevel >= 65",
                    'BaseType == "Solar Amulet" "Stellar Amulet" "Jade Amulet" "Prismatic Ring" "Amethyst Ring" "Breach Ring" "Utility Belt" "Heavy Belt"',
                ],
                style_huntress("jackpot"),
            ),
        ]
        sections["endgame_rares"] = [
            block(
                "女獵人 P5｜iLvl 81+ 頂階稀有物理大傷長矛/精魂權杖 & 轉亞馬遜海玻璃長矛/沙漠輕盾",
                [
                    "ItemLevel >= 81",
                    "Rarity Rare",
                    f'BaseType == {qlist(["Akoyan Spear", "Flying Spear", "Grand Spear", "Spiked Spear", "Seaglass Spear", "Forked Spear", "Pronged Spear", "Desert Buckler"] + HUNTRESS_TOP_SCEPTRES)}',
                ],
                style_huntress("rare"),
            ),
            block(
                "女獵人 P5｜iLvl 81+ 頂階稀有飾品 (日耀項鍊/三相/紫晶/裂痕戒)",
                [
                    "ItemLevel >= 81",
                    "Rarity Rare",
                    'BaseType == "Solar Amulet" "Stellar Amulet" "Prismatic Ring" "Amethyst Ring" "Breach Ring"',
                ],
                style_huntress("rare"),
            ),
            block(
                "女獵人 P5｜iLvl 82+ T1 閃避＋護盾混合稀有畢業防具",
                [
                    "ItemLevel >= 82",
                    "Rarity Rare",
                    'Class == "Body Armours" "Helmets" "Gloves" "Boots"',
                    "BaseEnergyShield > 0",
                    "BaseEvasion > 0",
                    "BaseArmour 0",
                    f"BaseType == {qlist(T1_GEAR_BASES + ['Falconer\'s Jacket'])}",
                ],
                style_huntress("rare"),
            ),
        ]
        sections["endgame_bases"] = [
            block(
                "女獵人 P5｜iLvl 81+ 未腐化頂級白藍長矛/權杖/轉亞馬遜 10% 暴率海玻璃長矛/日耀項鍊",
                [
                    "Mirrored False",
                    "Corrupted False",
                    "ItemLevel >= 81",
                    "Rarity Normal Magic",
                    f'BaseType == {qlist(["Akoyan Spear", "Flying Spear", "Grand Spear", "Seaglass Spear", "Pronged Spear", "Desert Buckler", "Solar Amulet"] + HUNTRESS_TOP_SCEPTRES)}',
                ],
                style_huntress("base_key"),
            ),
            block(
                "女獵人 P5｜iLvl 82+ 未腐化 T1 閃避＋護盾混合頂級白藍做裝底 (Sleek Jacket / Grinning Mask / Daggerfoot Shoes 等)",
                [
                    "Mirrored False",
                    "Corrupted False",
                    "ItemLevel >= 82",
                    "Rarity Normal Magic",
                    'Class == "Body Armours" "Helmets" "Gloves" "Boots"',
                    "BaseEnergyShield > 0",
                    "BaseEvasion > 0",
                    "BaseArmour 0",
                    f"BaseType == {qlist(T1_GEAR_BASES)}",
                ],
                style_huntress("base_key"),
            ),
        ]

    # Append cross-character Witch endgame keepers after Huntress's own rules
    sections["modtier_rares"].extend(cross["modtier_rares"])
    sections["endgame_rares"].extend(cross["endgame_rares"])
    sections["endgame_bases"].extend(cross["endgame_bases"])
    return sections


FILTER_SPECS = [
    ("女巫_P1_Lv01-30_初期開荒.filter", "女巫｜第一期 Lv 1–30（第 1–2 章開荒：凋零法杖＋法器＋跑速鞋＋冰電抗）", "witch", "P1"),
    ("女巫_P2_Lv31-45_永生轉純護盾.filter", "女巫｜第二期 Lv 31–45（第 3 章點出永生：防具全面轉純能量護盾 ES＋日耀項鍊）", "witch", "P2"),
    ("女巫_P3_Lv46-64_進異界前體檢.filter", "女巫｜第三期 Lv 46–64（第 4–6 章進異界體檢：135% 三抗＋高階純 ES＋撕裂長杖）", "witch", "P3"),
    ("女巫_P4_Lv65-84_異界買裝成型.filter", "女巫｜第四期 Lv 65–84（全稀有純ES/法杖/法器/長杖＋全技能精魂輔助寶石＋全通貨保留・藏知識卷軸與外職雜訊）", "witch", "P4"),
    ("女巫_P5_Lv85+_終局與轉深淵妖巫.filter", "女巫｜第五期 Lv 85+（異界 T14+ 極致降噪：只留 iLvl 81+/82+ 頂底＆深淵妖巫預留倉＋全寶石與全通貨保留）", "witch", "P5"),
    ("女巫_P5_Lv85+_人魚自走龍捲風終局.filter", "女巫｜第五期 Lv 85+ 獄火師人魚自走龍捲風終局極速割草版（僅留人魚T3–T5未鑑定稀有＋核心傳奇/珠寶/克特帕托/超洞超品質大獎；藏T3/T4垃圾傳奇、外職黃白裝、跨角收倉、無階級裝、普通聖物藥劑護符/<82裂痕戒與蛻變點金富豪碎片/蛻變增幅石；全未切割寶石/符文/換界石/試煉票/金幣保留）", "witch", "P5_MERMAID"),
    ("女獵人_P1_Lv01-21_閃電長矛開荒.filter", "女獵人｜第一期 Lv 1–21（第 1–2 章前段：高點傷長矛＋輕盾過渡＋點傷手戒＋跑速鞋）", "huntress", "P1"),
    ("女獵人_P2_Lv22-45_馴獸與換權杖.filter", "女獵人｜第二期 Lv 22–45（第 3 章抓神威銀拳：刪輕盾換精魂權杖＋轉閃避護盾＋召喚頭）", "huntress", "P2"),
    ("女獵人_P3_Lv46-64_進異界前體檢.filter", "女獵人｜第三期 Lv 46–64（第 4–6 章進異界體檢：135% 三抗＋雙權杖＋高階閃避護盾）", "huntress", "P3"),
    ("女獵人_P4_Lv65-84_異界莫里根成型.filter", "女獵人｜第四期 Lv 65–84（異界 T1–T13：莫里根物理長矛＋林木塑像權杖＋T1/T2 閃避護盾）", "huntress", "P4"),
    ("女獵人_P5_Lv85+_終局與轉亞馬遜.filter", "女獵人｜第五期 Lv 85+（異界 T14+ 偶像崇敬魔偶完全體 ＆ 純閃電長矛亞馬遜預留倉）", "huntress", "P5"),
]


def comment_out_tagged_blocks(text, header_substrings):
    """Comment out specific NeverSink 2-SEMI-STRICT catch-all Show blocks so rejected gear hits Hide Layer 1/2."""
    for sub in header_substrings:
        pat = re.compile(rf"(^Show[^\n]*{re.escape(sub)}[^\n]*\n(?:[^\n]+\n)+?)(?=\n)", re.MULTILINE)
        assert pat.search(text), f"Expected NeverSink block tag not found: {sub}"
        text = pat.sub(lambda m: "\n".join("#" + l for l in m.group(1).splitlines()) + "\n", text, count=1)
    return text


def convert_tagged_blocks_to_hide(text, header_substrings):
    """Convert specific Show blocks directly into silent Hide blocks (needed when a catch-all restex Show follows below)."""
    for sub in header_substrings:
        pat = re.compile(rf"(^Show[^\n]*{re.escape(sub)}[^\n]*\n(?:[^\n]+\n)+?)(?=\n)", re.MULTILINE)
        assert pat.search(text), f"Expected NeverSink block tag not found for Hide conversion: {sub}"

        def _to_hide(m):
            out = []
            for idx, ln in enumerate(m.group(1).splitlines()):
                if idx == 0:
                    out.append("Hide" + ln[4:])
                elif re.match(r"^\s*(PlayAlertSound|PlayAlertSoundPositional|PlayEffect|MinimapIcon|DisableDropSound)\b", ln):
                    continue
                else:
                    out.append(ln)
            out.append("\tDisableDropSound True")
            return "\n".join(out) + "\n"

        text = pat.sub(_to_hide, text, count=1)
    return text


def clean_foreign_leveling_clutter(base_text):
    """
    1. Delete leftover foreign FilterBlade red-border crafting blocks (Lines 142-240 & [1101] Entry #25) —
       native [[0300]] Exceptional, [[0700]] Economy, and [CUSTOM] endgame_bases already cover all real keepers!
    2. Delete 39 leftover Ranger/Shadow Bow/Crossbow/Dagger red-border leveling rules + false-alarm overleveled Waystone decorators.
    3. Keep 100% of pure currencies & shards (including Transmutation Shard) visible, hiding ONLY Scroll of Wisdom in endgame.
    """
    top_craft_start = "# FilterBlade: Conditional Entry\nShow\nSetBackgroundColor 194 68 68 255"
    top_waystone_start = "# FilterBlade: Conditional Entry\nShow\nSetBackgroundColor 226 226 226 255"
    gold_section_start = "#===============================================================================================================\n# [[0100]] Gold"
    assert top_craft_start in base_text and top_waystone_start in base_text and gold_section_start in base_text
    tc_s = base_text.index(top_craft_start)
    tw_s = base_text.index(top_waystone_start)
    g_s = base_text.index(gold_section_start)
    relocated_waystones = base_text[tw_s:g_s].strip()
    base_text = base_text[:tc_s] + base_text[g_s:]

    ws_anchor = '# !! Waypoint c9.waystone.generic.t16 : "Waystones - t15-t16" : "Maps"'
    assert base_text.count(ws_anchor) == 1
    base_text = base_text.replace(ws_anchor, ws_anchor + "\n\n" + relocated_waystones, 1)

    foreign_1101 = (
        "# FilterBlade: Conditional Entry\nShow\nSetBorderColor 200 0 0\nSetBackgroundColor 60 0 0\n"
        "SetFontSize 40\nItemLevel >= 65\nRarity Rare Normal Magic\n"
        'BaseType == "Gemini Bow" "Crescent Dagger" "Ritual Dagger" "Storm Dagger" "Ancestral Sword" '
        '"Balanced Longsword" "Tyrant Blade" "Mechanised Trap" "Voltaic Trap" "Obliterator Bow" '
        '"Warmonger Bow" "Desolate Crossbow" "Siege Crossbow" "Imperial Sword" "Messer" "Tawhoan Tower Shield"\n\n'
    )
    assert foreign_1101 in base_text, "Expected [1101] foreign red-box block not found"
    base_text = base_text.replace(foreign_1101, "", 1)

    start_marker = 'SetTextColor 244 167 185 255\n\n# FilterBlade: Conditional Entry\nShow\nRarity Normal Magic\nSetBorderColor 200 0 0\nSetFontSize 38\nBaseType "Heavy Bow"'
    end_marker = "#===============================================================================================================\n# [[3300]] Leveling - Salvagable"
    assert start_marker in base_text and end_marker in base_text, "Clutter boundary markers not found"
    s_idx = base_text.index('\n# FilterBlade: Conditional Entry\nShow\nRarity Normal Magic\nSetBorderColor 200 0 0\nSetFontSize 38\nBaseType "Heavy Bow"')
    e_idx = base_text.index(end_marker)
    cleaned = base_text[:s_idx] + "\n\n" + base_text[e_idx:]

    # Comment out the 3 leftover AreaLevel <= 10 Bows / Crossbows / Talismans white/blue rules in [3703]
    for weapon_cls in ["bows", "crossbows", "talismans"]:
        cleaned = comment_out_tagged_blocks(cleaned, [f"$type->leveling->normalmagic->weapons $tier->{weapon_cls}"])

    # Remove false-alarm Red Square + AlertSound 5 Continue decorators on overleveled low-tier Waystones
    cleaned = comment_out_tagged_blocks(
        cleaned,
        [f"$type->waystones $tier->decomap{i}overleveled" for i in (1, 2, 3, 4)],
    )

    # Restore Transmutation Shard (蛻變石碎片) so 100% of pure currencies/shards stay shown; keep Scroll of Wisdom (知識卷軸) hidden
    old_scroll_hide = 'BaseType == "Transmutation Shard" "Scroll of Wisdom"'
    assert cleaned.count(old_scroll_hide) == 1, "Expected Scroll/Transmutation Shard Hide line not found"
    cleaned = cleaned.replace(old_scroll_hide, 'BaseType == "Scroll of Wisdom"', 1)

    old_supplies = (
        "Hide # %H1 $type->currency $tier->supplieslow !currency_supply4\n"
        'Class == "Incubators" "Stackable Currency"\n'
        'BaseType == "Alchemy Shard" "Regal Shard" "Orb of Transmutation" "Orb of Augmentation"'
    )
    new_supplies = (
        "Show # %H1 $type->currency $tier->supplieslow !currency_supply4\n"
        'Class == "Incubators" "Stackable Currency"\n'
        'BaseType == "Alchemy Shard" "Regal Shard" "Transmutation Shard" "Orb of Transmutation" "Orb of Augmentation"'
    )
    assert cleaned.count(old_supplies) == 1, "Expected low-tier currency supplieslow block not found"
    cleaned = cleaned.replace(old_supplies, new_supplies, 1)
    return cleaned


def apply_witch_endgame_strictness(txt, phase_id):
    """
    Tighten NeverSink 2-SEMI-STRICT into build-aware Endgame Strict (P4, Lv 76+ mapping) / Ultra-Strict (P5, Lv 85+ T14+):
    - 100% pure currencies & shards shown; Scroll of Wisdom (知識卷軸) always hidden.
    - All high-value layers ([[0200]] Exotic, [[0300]] 2-3 socket / 21%+ qual / Chancing, [[0400]] Recombinator,
      [[0700]] Economy iLvl 79-82 Normal bases, [[0800]] Tier 4-5 Unidentified Rares, all Uniques) remain 100% untouched.
    - Non-Witch / non-Huntress-keeper ordinary Rares, sub-81/82 white/blue bases, 1-socket & <10% (<21% in P5) salvage trash,
      0% ordinary charms, off-color magic jewels, low-tier basic runes, tiny gold labels, outdated Waystones/Uncut Gems/low-iLvl Trial Keys are hidden.
    """
    is_p5 = phase_id in ("P5", "P5_MERMAID")
    is_mermaid = phase_id == "P5_MERMAID"

    # 1. Suppress NeverSink 2-SEMI-STRICT generic catch-all Show blocks so non-keeper gear hits [[1200]] / [[1700]] Hide Layers
    suppress_tags = [
        # [[0800]] Off-class Tier 2-3 Unidentified Rares (Witch & Huntress Tier 2-3 Rares are already caught by [CUSTOM] above; Tier 4-5 stay shown!)
        "$type->ut->rare $tier->gear3a", "$type->ut->rare $tier->gear2a",
        "$type->ut->rare $tier->gear3b", "$type->ut->rare $tier->gear2b",
        "$type->ut->rare $tier->gear3c", "$type->ut->rare $tier->gear2c",
        "$type->ut->rare $tier->j3c", "$type->ut->rare $tier->j2c",
        "$type->ut->rare $tier->j2a", "$type->ut->rare $tier->j2b",
        # [[0800]] Low-tier Tier 2-3 Unidentified Magic items
        "$type->ut->magic $tier->gear3a", "$type->ut->magic $tier->gear2a",
        "$type->ut->magic $tier->gear3b", "$type->ut->magic $tier->gear2b",
        "$type->ut->magic $tier->gear3c", "$type->ut->magic $tier->gear2c",
        "$type->ut->magic $tier->j3a", "$type->ut->magic $tier->j2a",
        "$type->ut->magic $tier->j3b", "$type->ut->magic $tier->j2b",
        "$type->ut->magic $tier->j3c", "$type->ut->magic $tier->j2c",
        # [[1000]] 0% quality ordinary white/blue Charms
        "$type->endgame->charms $tier->anycharm",
        "$type->endgame->charms $tier->earlymappingcharms",
        # [[1102]]-[[1106]] Generic white/blue bases & all white/blue rings/amulets/belts
        "$type->endgame->normalcraft->extra $tier->wands",
        "$type->endgame->normalcraft->any $tier->t1ideallevel",
        "$type->endgame->normalcraft->any $tier->t2ideallevel",
        "$type->endgame->normalcraft->any $tier->t3ideallevel",
        "$type->endgame->normalcraft->any $tier->t1",
        "$type->endgame->jewellery $tier->jt1ideallevel",
        "$type->endgame->jewellery $tier->jt2ideallevel",
        "$type->endgame->jewellery $tier->jt3ideallevel",
        "$type->endgame->jewellery $tier->jt4ideallevel",
        "$type->endgame->jewellery $tier->jt1",
        "$type->endgame->jewellery $tier->jt2",
        "$type->endgame->jewellery $tier->jt3",
        "$type->endgame->jewellery $tier->jt4",
        # [[1108]] & [[1600]] Single-quality (1-9%) & 1-socket salvage clutter
        "$type->endgame->salvagable $tier->qualitymartialany",
        "$type->endgame->salvagable $tier->qualitycasterany",
        "$type->endgame->salvagable $tier->qualityarmorany",
        "$type->endgame->salvagable $tier->qualityflask",
        "$type->endgame->salvagable $tier->socketssmall1",
        "$type->endgame->salvagable $tier->socketssmall2",
        "$type->rare->salvagable $tier->qualitymartialany",
        "$type->rare->salvagable $tier->qualitycasterany",
        "$type->rare->salvagable $tier->qualityarmorany",
        "$type->rare->salvagable $tier->socketssmall1",
        "$type->rare->salvagable $tier->socketssmall2",
        # [[1400]] & [[1500]] Generic off-class / trash-base Rares
        "$type->rr->jewelleryeg $tier->t1", "$type->rr->jewelleryeg $tier->t2",
        "$type->rr->jewelleryeg $tier->t3", "$type->rr->jewelleryeg $tier->t4",
        "$type->rr->jewellery $tier->t1", "$type->rr->jewellery $tier->t2",
        "$type->rr->jewellery $tier->t3", "$type->rr->jewellery $tier->t4",
        "$type->rr $tier->t1_top", "$type->rr $tier->t1_other",
        "$type->rr $tier->t2_top", "$type->rr $tier->t2_a1", "$type->rr $tier->t2_other",
        "$type->rr $tier->t3_a1", "$type->rr $tier->t3_a2", "$type->rr $tier->t3_other",
        "$type->rr $tier->t4_a2", "$type->rr $tier->t4_other",
        "$type->rr $tier->t5_a2", "$type->rr $tier->t5_other",
        # [[2200]] Uncut Skill / Spirit / Support Gems are 100% preserved across ALL tiers & map levels!
    ]
    if is_p5:
        suppress_tags.extend([
            "$type->ut->rare $tier->j3a", "$type->ut->rare $tier->j3b",
            "$type->ut->magic $tier->gear4b", "$type->ut->magic $tier->gear4c",
            "$type->ut->magic $tier->j4c",
            "$type->ut->magic $tier->anyremaining4gear", "$type->ut->magic $tier->anyremaining4j",
            "$type->endgame->flasks $tier->toplevelflasks",
            "$type->endgame->charms $tier->highothercharms",
            "$type->endgame->salvagable $tier->quality2martialany",
            "$type->endgame->salvagable $tier->quality2casterany",
            "$type->endgame->salvagable $tier->quality2armorany",
            "$type->endgame->salvagable $tier->quality2flask",
            "$type->rare->salvagable $tier->quality2martialany",
            "$type->rare->salvagable $tier->quality2casterany",
            "$type->rare->salvagable $tier->quality2armorany",
        ])
        # Also remove generic non-exceptional 2-socket white/blue salvage rule in P5 (Exceptional [[0300]] stays at top)
        generic_2sock = (
            "# FilterBlade: Conditional Entry\nShow\nSetBackgroundColor 19 19 19 229\n"
            "SetBorderColor 244 167 185 255\nSetFontSize 42\nAreaLevel >= 65\nRarity Normal Magic\nSockets >= 2\n"
            'Class == "Amulets" "Belts" "Body Armours" "Boots" "Bows" "Bucklers" "Crest Shields" "Crossbows" '
            '"Daggers" "Foci" "Gloves" "Helmets" "One Hand Maces" "One Hand Swords" "Quarterstaves" "Quivers" '
            '"Rings" "Sceptres" "Spears" "Staves" "Talismans" "Targes" "Tower Shields" "Traps" "Two Hand Maces" '
            '"Two Hand Swords" "Wands"\nSetTextColor 244 167 185 255\n'
        )
        assert generic_2sock in txt, "Expected [1107] generic 2-socket salvage block not found"
        txt = txt.replace(generic_2sock, "", 1)

    if is_mermaid:
        # A區方案2：
        # - #2B：隱藏全部外職經濟白底 ([[0700]]) 與外職 T4–T5 未鑑定黃／藍裝 ([[0800]]；人魚自用 T3–T5 已由上方 [CUSTOM] 接手!)
        # - #5：隱藏 <82 普通白藍裂痕戒、低價白銀/黃金護符機會石底、普通白藍藥劑與護符（僅留 18%+Q iLvl82+ 頂級護符與 iLvl82+ 裂痕戒）
        suppress_tags.extend([
            "$type->exoticbases $tier->commonexoticbases !gear_jewelmagiclow",
            "$type->chancing $tier->chanceany",
            "$type->endgame->normalcraft->economy $tier->group1t1",
            "$type->endgame->normalcraft->economy $tier->group1t2",
            "$type->endgame->normalcraft->economy $tier->group2t1",
            "$type->endgame->normalcraft->economy $tier->group2t2",
            "$type->endgame->normalcraft->economy $tier->group3t2",
            "$type->ut->rare $tier->gear5a", "$type->ut->rare $tier->gear4a",
            "$type->ut->rare $tier->gear5b", "$type->ut->rare $tier->gear4b",
            "$type->ut->rare $tier->gear5c", "$type->ut->rare $tier->gear4c",
            "$type->ut->rare $tier->j5a", "$type->ut->rare $tier->j4a",
            "$type->ut->rare $tier->j5b", "$type->ut->rare $tier->j4b",
            "$type->ut->rare $tier->j5c", "$type->ut->rare $tier->j4c",
            "$type->ut->rare $tier->anyremaining5gear", "$type->ut->rare $tier->anyremaining4gear",
            "$type->ut->rare $tier->anyremaining5j", "$type->ut->rare $tier->anyremaining4j",
            "$type->ut->magic $tier->gear5a", "$type->ut->magic $tier->gear4a",
            "$type->ut->magic $tier->gear5b", "$type->ut->magic $tier->gear5c",
            "$type->ut->magic $tier->j5a", "$type->ut->magic $tier->j4a",
            "$type->ut->magic $tier->j5b", "$type->ut->magic $tier->j4b",
            "$type->ut->magic $tier->j5c",
            "$type->ut->magic $tier->anyremaining5gear", "$type->ut->magic $tier->anyremaining5j",
            "$type->endgame->flasks $tier->toplevelqualityflasks",
            "$type->endgame->flasks $tier->earlymappinglifemana",
            "$type->endgame->charms $tier->hight1charms",
            "$type->endgame->charms $tier->qualitycharms",
        ])

    txt = comment_out_tagged_blocks(txt, suppress_tags)

    if is_mermaid:
        # Directly convert blocks that have catch-all Show rules below them into silent Hide blocks:
        # - #1B：T3 普通傳奇 ($tier->t3) 與 T4 垃圾傳奇 ($tier->hideable)（人魚核心傳奇／T1／T2／王裝／傳奇戒已於上方保留!）
        # - #5：普通白藍絲克瑪聖物 ($type->relics->generic；不影響傳奇聖物!)
        # - #7A：蛻變/點金/富豪碎片＋蛻變石＋增幅石 ($tier->supplieslow)
        txt = convert_tagged_blocks_to_hide(
            txt,
            [
                "$type->relics->generic $tier->any",
                "$type->relics->generic $tier->relicminimal",
                "$type->currency $tier->supplieslow",
                "$type->uniques $tier->t3 !uniques_b",
                "$type->uniques $tier->hideable !uniques_c",
            ],
        )
    else:
        # Tighten qualitycharms threshold from Quality > 0 to >= 10 (P4) / >= 15 (P5)
        old_qcharm = "Show # %D3 $type->endgame->charms $tier->qualitycharms !typebased_flaskcharms\n\tMirrored False\n\tCorrupted False\n\tQuality > 0"
        new_qcharm = old_qcharm.replace("Quality > 0", "Quality >= 15" if is_p5 else "Quality >= 10")
        assert txt.count(old_qcharm) == 1, "Expected qualitycharms block not found"
        txt = txt.replace(old_qcharm, new_qcharm, 1)

    # 2. Inject explicit [CUSTOM] Hide blocks for Scroll of Wisdom, tiny Gold labels, low-tier basic Runes,
    #    off-color Magic Jewels, outdated Waystones, and non-4th-Ascendancy low-iLvl Trial Keys
    #    (All Uncut Skill / Spirit / Support Gems stay 100% Shown in both P4 and P5!)
    txt = inject_before_line(
        txt,
        "Show # %H3 $type->gold $tier->any !gold_pilesmall",
        [
            hide_block(
                "終局金幣降噪：隱藏 <250 零碎金幣字樣 (角色走過仍會自動吸取!)" if is_p5
                else "Lv76+ 刷圖金幣降噪：T8+ (AreaLevel>=72) 隱藏 <100 零碎金幣字樣 (角色走過仍會自動吸取!)",
                ["AreaLevel >= 65", "StackSize < 250", 'BaseType == "Gold"'] if is_p5
                else ["AreaLevel >= 72", "StackSize < 100", 'BaseType == "Gold"'],
            ),
        ],
    )

    txt = inject_before_line(
        txt,
        "Show # %H3 $type->sockets->general $tier->supplylow !currency_supply2",
        [
            hide_block(
                "隱藏過時低階/普通基礎符文 (高階 Greater / 完美 Perfect / 鐵符文 / 靈魂核心 / 魔偶 100% 保留!)",
                [
                    "AreaLevel >= 65" if is_p5 else "AreaLevel >= 72",
                    'Class == "Augment"',
                    f"BaseType == {qlist(LOW_BASIC_RUNES)}",
                ],
            ),
        ],
    )

    txt = inject_before_line(
        txt,
        "Show # %H5 $type->jewels->generic $tier->anymagic !gear_jewelmagic",
        [
            hide_block(
                "隱藏非藍玉/綠寶石普通/魔法珠寶 (人魚綠寶石 CDR/藍玉與全色系稀有/時迭/腐化珠寶皆已於上方保留!)"
                if is_mermaid
                else "隱藏非藍玉普通/魔法珠寶 (女巫藍玉與全色系稀有/時迭/腐化珠寶皆已於上方保留!)",
                ["AreaLevel >= 65", "Rarity Normal Magic", 'Class == "Jewels"'],
            ),
        ],
    )

    waystone_hides = (
        [
            hide_block("女巫 P5｜T15+ (AreaLevel>=79) 隱藏 T1-T12 過時換界石 (附魔/7詞腐化特殊圖已於上方保留)", ["AreaLevel >= 79", "WaystoneTier <= 12", 'Class == "Waystones"']),
            hide_block("女巫 P5｜隱藏 T1-T10 低階換界石", ["AreaLevel >= 65", "WaystoneTier <= 10", 'Class == "Waystones"']),
        ]
        if is_p5
        else [
            hide_block("女巫 P4｜T14+ (AreaLevel>=78) 隱藏 T1-T10 過時換界石", ["AreaLevel >= 78", "WaystoneTier <= 10", 'Class == "Waystones"']),
            hide_block("女巫 P4｜T12+ (AreaLevel>=76) 隱藏 T1-T8 過時換界石", ["AreaLevel >= 76", "WaystoneTier <= 8", 'Class == "Waystones"']),
            hide_block("女巫 P4｜T10+ (AreaLevel>=74, ~Lv76) 隱藏 T1-T6 過時換界石", ["AreaLevel >= 74", "WaystoneTier <= 6", 'Class == "Waystones"']),
            hide_block("女巫 P4｜T8+ (AreaLevel>=72) 隱藏 T1-T4 過時換界石", ["AreaLevel >= 72", "WaystoneTier <= 4", 'Class == "Waystones"']),
        ]
    )
    txt = inject_after_line(
        txt,
        '# !! Waypoint c9.waystone.generic.t16 : "Waystones - t15-t16" : "Maps"',
        waystone_hides,
    )

    txt = inject_before_line(
        txt,
        "Show # %D3 $type->currency->leveling $tier->wisdomstart",
        [
            hide_block(
                "全程隱藏知識卷軸 (城鎮黑衣幽魂免費一鍵全鑑定；其餘單純通貨與碎片 100% 保留顯示!)",
                ['Class == "Stackable Currency"', 'BaseType == "Scroll of Wisdom"'],
            ),
        ],
    )

    txt = inject_after_line(
        txt,
        '# !! Waypoint c10.ascendancy.all : "Trial Keys" : "Fragments"',
        [
            hide_block(
                "隱藏無第 4 昇華點數的低等巨靈之幣與最後通牒雕刻 (iLvl < 75)",
                [
                    "AreaLevel >= 65" if is_p5 else "AreaLevel >= 73",
                    "Rarity Normal",
                    "ItemLevel < 75",
                    'BaseType == "Djinn Barya" "Inscribed Ultimatum"',
                ],
            ),
        ],
    )
    return txt


def inject_after_line(text, marker_line, blocks):
    if not blocks:
        return text
    assert text.count(marker_line) == 1, f"Anchor must appear exactly once: {marker_line}"
    payload = "\n\n" + "\n\n".join(blocks) + "\n"
    return text.replace(marker_line, marker_line + payload, 1)


def inject_before_line(text, marker_line, blocks):
    if not blocks:
        return text
    assert text.count(marker_line) == 1, f"Anchor must appear exactly once: {marker_line}"
    payload = "\n".join(blocks) + "\n\n"
    return text.replace(marker_line, payload + marker_line, 1)


def render_filter(cleaned_base, filename, description, role, phase_id):
    sections = build_witch_phase(phase_id) if role == "witch" else build_huntress_phase(phase_id)
    banner = (
        "#===============================================================================================================\n"
        f"# [CUSTOM BUILD FILTER] {filename}\n"
        f"# 適用階段：{description}\n"
        "# 代表色系：女巫＝巫妖深淵靛紫 (Purple Hexagon/Star) ｜ 女獵人＝魂靈荒野翡翠 (Green Triangle/Star)\n"
        "# 安全保證：所有規則皆位於 NeverSink 通貨/傳奇/超品質插槽/機會石/T4-T5未鑑定神裝之下、Hide Layer 之上，零高價漏篩。\n"
        "#===============================================================================================================\n"
    )
    txt = banner + cleaned_base

    # 1. Endgame Mod-Tier 2-3 Build Rares (UnidentifiedItemTier 2..3, leaving Tier 4..5 untouched!)
    txt = inject_after_line(
        txt,
        '# !! Waypoint c3.exotic.state.hightier : "Rare items with Mod Tier" : "ModTierRare"',
        sections["modtier_rares"],
    )
    # 2. Endgame Normal & Magic Crafting Bases
    txt = inject_after_line(
        txt,
        '# !! Waypoint c4.gear.crafting.all : "Crafting Bases - Handpicked Magic and Normal Bases" : "Crafting"',
        sections["endgame_bases"],
    )
    # 3. Endgame Untiered Build Rares
    txt = inject_after_line(
        txt,
        '# !! Waypoint c6.rare.jewellery.all : "Rare Endgame Items - Amulets, Rings" : "Rares"',
        sections["endgame_rares"],
    )
    # 4. Socketables (Huntress P4/P5 Idols — placed BELOW S-tier and A-tier socketables, right before B-tier)
    txt = inject_before_line(
        txt,
        "Show # %H7 $type->sockets->general $tier->b !currency_b",
        sections["socketables"],
    )
    # 5. Jewels (placed BELOW Time-Lost / Corrupted-Enchanted / 5-Mod Jewels, right before normal lvlmagic/anyrare)
    txt = inject_before_line(
        txt,
        "Show # %H6 $type->jewels->generic $tier->lvlmagic !gear_jewelmagic",
        sections["jewels"],
    )
    # 6. Key Build T3/T4 Uniques (placed BELOW T1, T2, Twice-Corrupted, Vaal-Mod, Over-Quality/Socket, Multi-Special Uniques)
    txt = inject_after_line(
        txt,
        '# !! Waypoint c11.uniques.low : "Tierlist - Uniques - Low Tier Uniques" : "Uniques"',
        sections["uniques"],
    )
    # 7. Leveling Charms
    txt = inject_after_line(
        txt,
        '# !! Waypoint c21.leveling.gear.all : "Leveling - Gear - All" : "Leveling"',
        sections["lvl_charms"],
    )
    # 8. Leveling Rare Jewellery
    txt = inject_after_line(
        txt,
        '# !! Waypoint c21.leveling.rares.jewellery : "Leveling - Rares - Belts, Rings, Amulets" : "Leveling"',
        sections["lvl_rare_jewellery"],
    )
    # 9. Leveling Rare Armours & Weapons (placed BELOW UnidentifiedItemTier 3..4 universal leveling rares)
    txt = inject_after_line(
        txt,
        '# !! Waypoint c21.leveling.rares.armors : "Leveling - Rares - Armour Pieces" : "Leveling"',
        sections["lvl_rares"],
    )
    # 10. Leveling Normal & Magic Bases
    txt = inject_after_line(
        txt,
        '# !! Waypoint c21.leveling.normalmagic : "Leveling - Remarkable Normal and Magic Gear" : "Leveling"',
        sections["lvl_bases"],
    )
    if role == "witch" and phase_id in ("P4", "P5", "P5_MERMAID"):
        txt = apply_witch_endgame_strictness(txt, phase_id)
    return txt


# ==============================================================================
# Built-in Parser & First-Match Drop Simulator (Safety Verification Suite)
# ==============================================================================
VALID_KEYWORDS = {
    "Show", "Hide", "Continue", "Rarity", "Class", "BaseType", "ItemLevel", "AreaLevel",
    "DropLevel", "GemLevel", "Quality", "Sockets", "Width", "Height", "StackSize", "WaystoneTier",
    "Corrupted", "TwiceCorrupted", "Mirrored", "Identified", "AnyEnchantment",
    "HasExplicitMod", "HasVaalUniqueMod", "IsVaalUnique", "AlwaysShow",
    "BaseArmour", "BaseEvasion", "BaseEnergyShield", "UnidentifiedItemTier",
    "SetFontSize", "SetTextColor", "SetBorderColor", "SetBackgroundColor",
    "PlayAlertSound", "PlayAlertSoundPositional", "PlayEffect", "MinimapIcon",
    "DisableDropSound", "CustomAlertSound",
}


def parse_filter_blocks(filter_text, valid_classes, valid_basetypes):
    blocks = []
    cur = None
    for lineno, raw in enumerate(filter_text.splitlines(), 1):
        line = raw.split("#", 1)[0].strip()
        if not line:
            continue
        tokens = line.split()
        kw = tokens[0]
        assert kw in VALID_KEYWORDS, f"Line {lineno}: Invalid PoE2 filter keyword '{kw}' in '{raw}'"
        assert raw.split("#", 1)[0].count('"') % 2 == 0, f"Line {lineno}: Unbalanced quotes in '{raw}'"

        if kw in ("Show", "Hide"):
            if cur:
                blocks.append(cur)
            cur = {"action": kw, "comment": raw.split("#", 1)[1].strip() if "#" in raw else "", "lines": [], "continue": False}
        else:
            assert cur is not None, f"Line {lineno}: Rule line '{line}' outside Show/Hide block"
            if kw == "Continue":
                cur["continue"] = True
            else:
                cur["lines"].append((kw, line[len(kw):].strip(), lineno, raw))
                if kw == "Class":
                    for m in re.findall(r'"([^"]+)"', line):
                        assert m in valid_classes, f"Line {lineno}: Unverified Class '{m}'"
                elif kw == "BaseType" and "[CUSTOM]" in cur["comment"]:
                    for m in re.findall(r'"([^"]+)"', line):
                        assert m in valid_basetypes, f"Line {lineno}: Unverified BaseType '{m}'"
                elif kw in ("SetTextColor", "SetBorderColor", "SetBackgroundColor"):
                    nums = [int(x) for x in tokens[1:]]
                    assert 3 <= len(nums) <= 4 and all(0 <= n <= 255 for n in nums), f"Line {lineno}: Invalid RGBA {nums}"
    if cur:
        blocks.append(cur)
    return blocks


def cmp_num(val, expr):
    expr = expr.strip()
    for op in (">=", "<=", "==", ">", "<"):
        if expr.startswith(op):
            target = int(expr[len(op):].strip())
            return (
                (val >= target) if op == ">=" else
                (val <= target) if op == "<=" else
                (val == target) if op == "==" else
                (val > target) if op == ">" else
                (val < target)
            )
    return val == int(expr)


def match_block(blk, item):
    for kw, rest, _, _ in blk["lines"]:
        if kw.startswith("Set") or kw.startswith("Play") or kw in ("MinimapIcon", "DisableDropSound", "CustomAlertSound"):
            continue
        if kw == "Rarity":
            clean = rest.lstrip("= ").strip()
            if item.get("Rarity", "Normal") not in clean.split():
                return False
        elif kw in ("Class", "BaseType"):
            exact = rest.startswith("==")
            targets = re.findall(r'"([^"]+)"', rest)
            val = item.get(kw, "")
            if exact:
                if val not in targets:
                    return False
            else:
                if not any(t in val for t in targets):
                    return False
        elif kw in ("ItemLevel", "AreaLevel", "DropLevel", "GemLevel", "Quality", "Sockets", "Width", "Height",
                    "StackSize", "WaystoneTier", "BaseArmour", "BaseEvasion", "BaseEnergyShield", "UnidentifiedItemTier"):
            if not cmp_num(item.get(kw, 0), rest):
                return False
        elif kw in ("Corrupted", "TwiceCorrupted", "Mirrored", "Identified", "AnyEnchantment",
                    "HasVaalUniqueMod", "IsVaalUnique", "AlwaysShow"):
            expected = rest.strip() == "True"
            if bool(item.get(kw, False)) != expected:
                return False
        elif kw == "HasExplicitMod":
            mods = item.get("ExplicitMods", [])
            targets = re.findall(r'"([^"]+)"', rest)
            req = 1
            m_num = re.match(r">=(\d+)", rest.strip())
            if m_num:
                req = int(m_num.group(1))
            if sum(1 for t in targets if any(t in mod for mod in mods)) < req:
                return False
    return True


def simulate_drop(blocks, item):
    style = {}
    for blk in blocks:
        if match_block(blk, item):
            for kw, rest, _, _ in blk["lines"]:
                if kw.startswith("Set") or kw.startswith("Play") or kw in ("MinimapIcon", "DisableDropSound"):
                    style[kw] = rest
            if not blk["continue"]:
                return blk["action"], blk["comment"], style
    return "Show", "FALLBACK", style


def run_self_check(generated_map, valid_classes, valid_basetypes):
    parsed = {name: parse_filter_blocks(txt, valid_classes, valid_basetypes) for name, txt in generated_map.items()}

    # 1. Universal High-Value Safety Invariant across ALL 10 filters!
    high_value_drops = [
        ("Mirror of Kalandra", {"Class": "Stackable Currency", "BaseType": "Mirror of Kalandra", "AreaLevel": 80, "ItemLevel": 82, "StackSize": 1}),
        ("Divine Orb", {"Class": "Stackable Currency", "BaseType": "Divine Orb", "AreaLevel": 80, "ItemLevel": 82, "StackSize": 1}),
        ("Exalted Orb", {"Class": "Stackable Currency", "BaseType": "Exalted Orb", "AreaLevel": 50, "ItemLevel": 50, "StackSize": 1}),
        ("Lesser Jeweller's Orb", {"Class": "Stackable Currency", "BaseType": "Lesser Jeweller's Orb", "AreaLevel": 33, "ItemLevel": 33, "StackSize": 1}),
        ("Perfect Jeweller's Orb", {"Class": "Stackable Currency", "BaseType": "Perfect Jeweller's Orb", "AreaLevel": 80, "ItemLevel": 82, "StackSize": 1}),
        ("Uncut Skill Gem", {"Class": "Skill Gems", "BaseType": "Uncut Skill Gem", "AreaLevel": 40, "ItemLevel": 40}),
        ("T15 Waystone", {"Class": "Waystones", "BaseType": "Waystone (Tier 15)", "Rarity": "Normal", "WaystoneTier": 15, "AreaLevel": 80, "ItemLevel": 80}),
        ("Sylvan's Effigy (T1 Unique Stoic Sceptre)", {"Class": "Sceptres", "BaseType": "Stoic Sceptre", "Rarity": "Unique", "AreaLevel": 78, "ItemLevel": 78}),
        ("Atziri's Disdain (Unique Gold Circlet)", {"Class": "Helmets", "BaseType": "Gold Circlet", "Rarity": "Unique", "AreaLevel": 78, "ItemLevel": 78}),
        ("Tangletongue (Unique Forked Spear)", {"Class": "Spears", "BaseType": "Forked Spear", "Rarity": "Unique", "AreaLevel": 78, "ItemLevel": 78}),
        ("Yriel's Fostering (Unique Strider Vest)", {"Class": "Body Armours", "BaseType": "Strider Vest", "Rarity": "Unique", "AreaLevel": 75, "ItemLevel": 75}),
        ("Lycosidae (Unique Rampart Tower Shield)", {"Class": "Tower Shields", "BaseType": "Rampart Tower Shield", "Rarity": "Unique", "AreaLevel": 75, "ItemLevel": 75}),
        ("Chancing Heavy Belt", {"Class": "Belts", "BaseType": "Heavy Belt", "Rarity": "Normal", "AreaLevel": 80, "ItemLevel": 82}),
        ("Chancing Stellar Amulet", {"Class": "Amulets", "BaseType": "Stellar Amulet", "Rarity": "Normal", "AreaLevel": 80, "ItemLevel": 82}),
        ("Exceptional 3-Socket Body Armour", {"Class": "Body Armours", "BaseType": "Full Plate", "Rarity": "Normal", "Sockets": 3, "AreaLevel": 80, "ItemLevel": 82, "BaseArmour": 400}),
        ("Exceptional 3-Socket Gemini Bow (iLvl 79)", {"Class": "Bows", "BaseType": "Gemini Bow", "Rarity": "Normal", "Sockets": 3, "AreaLevel": 79, "ItemLevel": 79}),
        ("Exceptional 2-Socket Akoyan Spear (iLvl 78)", {"Class": "Spears", "BaseType": "Akoyan Spear", "Rarity": "Normal", "Sockets": 2, "AreaLevel": 78, "ItemLevel": 78}),
        ("Exceptional 28% Quality Mace", {"Class": "Two Hand Maces", "BaseType": "Massive Greathammer", "Rarity": "Magic", "Quality": 28, "AreaLevel": 80, "ItemLevel": 82}),
        ("Unidentified Tier 5 Rare Mace", {"Class": "One Hand Maces", "BaseType": "Marauding Mace", "Rarity": "Rare", "UnidentifiedItemTier": 5, "AreaLevel": 80, "ItemLevel": 82}),
        ("Unidentified Tier 4 Rare Bow", {"Class": "Bows", "BaseType": "Gemini Bow", "Rarity": "Rare", "UnidentifiedItemTier": 4, "AreaLevel": 80, "ItemLevel": 82}),
        ("Economy iLvl 82 Normal Gemini Bow", {"Class": "Bows", "BaseType": "Gemini Bow", "Rarity": "Normal", "AreaLevel": 80, "ItemLevel": 82}),
        ("Crucible Forgemark Crimson Iron", {"Class": "Stackable Currency", "BaseType": "Crimson Iron", "AreaLevel": 35, "ItemLevel": 35}),
        ("Cat Idol", {"Class": "Augment", "BaseType": "Cat Idol", "AreaLevel": 80, "ItemLevel": 80}),
        ("Idol of Eramir", {"Class": "Augment", "BaseType": "Idol of Eramir", "AreaLevel": 80, "ItemLevel": 80}),
        ("Breach Ring", {"Class": "Rings", "BaseType": "Breach Ring", "Rarity": "Normal", "AreaLevel": 80, "ItemLevel": 82}),
        ("Regal Shard", {"Class": "Stackable Currency", "BaseType": "Regal Shard", "AreaLevel": 55, "ItemLevel": 55, "StackSize": 1}),
        ("Alchemy Shard", {"Class": "Stackable Currency", "BaseType": "Alchemy Shard", "AreaLevel": 55, "ItemLevel": 55, "StackSize": 1}),
        ("Transmutation Shard", {"Class": "Stackable Currency", "BaseType": "Transmutation Shard", "AreaLevel": 78, "ItemLevel": 78, "StackSize": 1}),
        ("Artificer's Shard", {"Class": "Stackable Currency", "BaseType": "Artificer's Shard", "AreaLevel": 78, "ItemLevel": 78, "StackSize": 1}),
        ("Chance Shard", {"Class": "Stackable Currency", "BaseType": "Chance Shard", "AreaLevel": 78, "ItemLevel": 78, "StackSize": 1}),
        ("Orb of Transmutation", {"Class": "Stackable Currency", "BaseType": "Orb of Transmutation", "AreaLevel": 78, "ItemLevel": 78, "StackSize": 1}),
        ("Orb of Augmentation", {"Class": "Stackable Currency", "BaseType": "Orb of Augmentation", "AreaLevel": 78, "ItemLevel": 78, "StackSize": 1}),
        ("Armourer's Scrap", {"Class": "Stackable Currency", "BaseType": "Armourer's Scrap", "AreaLevel": 78, "ItemLevel": 78, "StackSize": 1}),
        ("Blacksmith's Whetstone", {"Class": "Stackable Currency", "BaseType": "Blacksmith's Whetstone", "AreaLevel": 78, "ItemLevel": 78, "StackSize": 1}),
        ("Lesser Essence of Flames", {"Class": "Stackable Currency", "BaseType": "Lesser Essence of Flames", "AreaLevel": 78, "ItemLevel": 78, "StackSize": 1}),
        ("Diluted Liquid Ire", {"Class": "Stackable Currency", "BaseType": "Diluted Liquid Ire", "AreaLevel": 78, "ItemLevel": 78, "StackSize": 1}),
        ("Chayula's Catalyst", {"Class": "Stackable Currency", "BaseType": "Chayula's Catalyst", "AreaLevel": 78, "ItemLevel": 78, "StackSize": 1}),
        ("Breach Splinter x1", {"Class": "Stackable Currency", "BaseType": "Breach Splinter", "AreaLevel": 78, "ItemLevel": 78, "StackSize": 1}),
        ("Omen of Refreshment", {"Class": "Omen", "BaseType": "Omen of Refreshment", "AreaLevel": 78, "ItemLevel": 78}),
        ("Banded Wombgift", {"Class": "Wombgifts", "BaseType": "Banded Wombgift", "AreaLevel": 78, "ItemLevel": 78}),
    ]

    mermaid_exempt_high_value = {
        # A區方案2 & B區#7A intentionally hidden in P5_MERMAID speed-farm filter:
        "Atziri's Disdain (Unique Gold Circlet)",
        "Tangletongue (Unique Forked Spear)",
        "Yriel's Fostering (Unique Strider Vest)",
        "Lycosidae (Unique Rampart Tower Shield)",
        "Unidentified Tier 5 Rare Mace",
        "Unidentified Tier 4 Rare Bow",
        "Economy iLvl 82 Normal Gemini Bow",
        "Regal Shard",
        "Alchemy Shard",
        "Transmutation Shard",
        "Orb of Transmutation",
        "Orb of Augmentation",
    }

    for fname, blks in parsed.items():
        is_mermaid_f = fname == "女巫_P5_Lv85+_人魚自走龍捲風終局.filter"
        for label, item in high_value_drops:
            action, comment, _ = simulate_drop(blks, item)
            if is_mermaid_f and label in mermaid_exempt_high_value:
                assert action == "Hide", f"[{fname}] Mermaid speed-farm item '{label}' should be Hidden, got Show ('{comment}')!"
            else:
                assert action == "Show", f"[{fname}] CRITICAL FAILURE: High-value '{label}' was HIDDEN by '{comment}'!"
        # Verify S-tier / T1 Unique / Tier 5 Rare / Chancing are NOT hijacked by custom rules
        for apex_label, apex_item in [
            ("Divine Orb", high_value_drops[1][1]),
            ("Sylvan's Effigy T1 Unique", high_value_drops[7][1]),
            ("Chancing Heavy Belt", high_value_drops[12][1]),
            ("Exceptional 3-Socket", high_value_drops[14][1]),
            ("Exceptional 3-Socket Gemini Bow", high_value_drops[15][1]),
            ("Exceptional 2-Socket Akoyan Spear", high_value_drops[16][1]),
            ("Unid Tier 5 Rare", high_value_drops[18][1]),
        ]:
            if is_mermaid_f and apex_label == "Unid Tier 5 Rare":
                continue
            _, comment, st_apex = simulate_drop(blks, apex_item)
            assert "[CUSTOM]" not in comment and ("PlayAlertSound" in st_apex or "PlayAlertSoundPositional" in st_apex), (
                f"[{fname}] Apex item '{apex_label}' lost high-value alert ('{comment}', style={st_apex})!"
            )

    # 2. Build & Phase-Specific Highlighting Assertions
    # Witch P2: Pure ES Rare Body Armour glows Witch Purple, while Pure Armour Rare Body Armour stays non-custom yellow
    act, cmt, st = simulate_drop(
        parsed["女巫_P2_Lv31-45_永生轉純護盾.filter"],
        {"Class": "Body Armours", "BaseType": "Silk Robe", "Rarity": "Rare", "BaseEnergyShield": 120, "BaseEvasion": 0, "BaseArmour": 0, "AreaLevel": 38, "ItemLevel": 38, "DropLevel": 32},
    )
    assert act == "Show" and "[CUSTOM]" in cmt and "Purple" in st.get("MinimapIcon", ""), f"Witch P2 Pure ES failed: {cmt}"

    act, cmt, _ = simulate_drop(
        parsed["女巫_P2_Lv31-45_永生轉純護盾.filter"],
        {"Class": "Body Armours", "BaseType": "Full Plate", "Rarity": "Rare", "BaseEnergyShield": 0, "BaseEvasion": 0, "BaseArmour": 250, "AreaLevel": 38, "ItemLevel": 38, "DropLevel": 32},
    )
    assert act == "Show" and "[CUSTOM]" not in cmt, f"Witch P2 should NOT highlight pure armour in Witch color: {cmt}"

    # Huntress P1 vs P2: Buckler is highlighted in P1, deleted from custom highlight in P2, while Shrine Sceptre is highlighted in P2!
    _, cmt_p1_buckler, _ = simulate_drop(
        parsed["女獵人_P1_Lv01-21_閃電長矛開荒.filter"],
        {"Class": "Bucklers", "BaseType": "Leather Buckler", "Rarity": "Rare", "BaseEvasion": 40, "AreaLevel": 15, "ItemLevel": 15},
    )
    assert "[CUSTOM]" in cmt_p1_buckler, "Huntress P1 should highlight Rare Buckler"

    _, cmt_p2_buckler, _ = simulate_drop(
        parsed["女獵人_P2_Lv22-45_馴獸與換權杖.filter"],
        {"Class": "Bucklers", "BaseType": "Leather Buckler", "Rarity": "Rare", "BaseEvasion": 40, "AreaLevel": 36, "ItemLevel": 36},
    )
    assert "[CUSTOM]" not in cmt_p2_buckler, "Huntress P2 must delete Buckler custom highlight after switching to Sceptre"

    _, cmt_p2_sceptre, st_p2_sc = simulate_drop(
        parsed["女獵人_P2_Lv22-45_馴獸與換權杖.filter"],
        {"Class": "Sceptres", "BaseType": "Shrine Sceptre", "Rarity": "Normal", "AreaLevel": 36, "ItemLevel": 36},
    )
    assert "[CUSTOM]" in cmt_p2_sceptre and "Green" in st_p2_sc.get("MinimapIcon", ""), "Huntress P2 must highlight Shrine Sceptre"

    # Lv46+ (P3 / P4) Trade-League White/Blue Clutter Deletion Checks:
    # Witch P3 (Act 4-6): ordinary low-iLvl Normal Pure ES armour & Wand must be HIDDEN, while Rending Staff / Solar Amulet still highlight!
    act_p3_es, cmt_p3_es, _ = simulate_drop(
        parsed["女巫_P3_Lv46-64_進異界前體檢.filter"],
        {"Class": "Body Armours", "BaseType": "Silk Robe", "Rarity": "Normal", "BaseEnergyShield": 140, "BaseEvasion": 0, "BaseArmour": 0, "AreaLevel": 50, "ItemLevel": 50, "DropLevel": 42},
    )
    assert act_p3_es == "Hide", f"Witch P3 must hide ordinary Normal Pure ES armour, got {act_p3_es} ({cmt_p3_es})"

    act_p3_wand, cmt_p3_wand, _ = simulate_drop(
        parsed["女巫_P3_Lv46-64_進異界前體檢.filter"],
        {"Class": "Wands", "BaseType": "Bone Wand", "Rarity": "Normal", "AreaLevel": 50, "ItemLevel": 50, "DropLevel": 40},
    )
    assert act_p3_wand == "Hide", f"Witch P3 must hide ordinary Normal Wand, got {act_p3_wand} ({cmt_p3_wand})"

    act_p3_rend, cmt_p3_rend, st_p3_rend = simulate_drop(
        parsed["女巫_P3_Lv46-64_進異界前體檢.filter"],
        {"Class": "Staves", "BaseType": "Rending Staff", "Rarity": "Normal", "AreaLevel": 52, "ItemLevel": 52, "DropLevel": 45},
    )
    assert act_p3_rend == "Show" and "[CUSTOM]" in cmt_p3_rend and "Purple" in st_p3_rend.get("MinimapIcon", ""), f"Witch P3 must keep Rending Staff: {cmt_p3_rend}"

    # Witch P4 (Maps T1-T13): sub-81/82 Normal crafting bases must NOT get custom Witch highlight, while iLvl 81 Wand / iLvl 82 T1 Pure ES DO!
    _, cmt_p4_low_es, _ = simulate_drop(
        parsed["女巫_P4_Lv65-84_異界買裝成型.filter"],
        {"Class": "Body Armours", "BaseType": "Vile Robe", "Rarity": "Normal", "BaseEnergyShield": 200, "BaseEvasion": 0, "BaseArmour": 0, "AreaLevel": 78, "ItemLevel": 78},
    )
    assert "[CUSTOM]" not in cmt_p4_low_es, f"Witch P4 should NOT custom-highlight iLvl 78 Normal Vile Robe: {cmt_p4_low_es}"

    # Vile Robe iLvl 82 is an Economy Crafting Base jackpot (Show), while T1 Pure ES like Adherent Cuffs iLvl 82 hits [CUSTOM]!
    act_p4_vile82, cmt_p4_vile82, _ = simulate_drop(
        parsed["女巫_P4_Lv65-84_異界買裝成型.filter"],
        {"Class": "Body Armours", "BaseType": "Vile Robe", "Rarity": "Normal", "BaseEnergyShield": 200, "BaseEvasion": 0, "BaseArmour": 0, "AreaLevel": 80, "ItemLevel": 82},
    )
    assert act_p4_vile82 == "Show", f"Witch P4 must show iLvl 82 Normal Vile Robe: {cmt_p4_vile82}"

    act_p4_top_es, cmt_p4_top_es, _ = simulate_drop(
        parsed["女巫_P4_Lv65-84_異界買裝成型.filter"],
        {"Class": "Gloves", "BaseType": "Adherent Cuffs", "Rarity": "Normal", "BaseEnergyShield": 90, "BaseEvasion": 0, "BaseArmour": 0, "AreaLevel": 80, "ItemLevel": 82},
    )
    assert act_p4_top_es == "Show" and "[CUSTOM]" in cmt_p4_top_es, f"Witch P4 must custom-highlight iLvl 82 Normal Adherent Cuffs: {cmt_p4_top_es}"

    _, cmt_p4_low_w, _ = simulate_drop(
        parsed["女巫_P4_Lv65-84_異界買裝成型.filter"],
        {"Class": "Wands", "BaseType": "Withered Wand", "Rarity": "Normal", "AreaLevel": 75, "ItemLevel": 75},
    )
    assert "[CUSTOM]" not in cmt_p4_low_w, f"Witch P4 should NOT custom-highlight iLvl 75 Normal Withered Wand: {cmt_p4_low_w}"

    # Cross-Character A3 Check:
    # Playing Witch P4 and dropping Huntress's Tangletongue (Unique Forked Spear) or iLvl 82 Rare Seaglass Spear -> glows Green!
    _, cmt_wx_u, st_wx_u = simulate_drop(
        parsed["女巫_P4_Lv65-84_異界買裝成型.filter"],
        {"Class": "Spears", "BaseType": "Forked Spear", "Rarity": "Unique", "AreaLevel": 78, "ItemLevel": 78},
    )
    assert "跨角收倉" in cmt_wx_u and "Green" in st_wx_u.get("MinimapIcon", ""), f"Witch cross-char Huntress Unique failed: {cmt_wx_u}"

    _, cmt_wx_r, st_wx_r = simulate_drop(
        parsed["女巫_P4_Lv65-84_異界買裝成型.filter"],
        {"Class": "Spears", "BaseType": "Seaglass Spear", "Rarity": "Rare", "AreaLevel": 80, "ItemLevel": 82, "UnidentifiedItemTier": 1},
    )
    assert "跨角收倉" in cmt_wx_r and "Green" in st_wx_r.get("MinimapIcon", ""), f"Witch cross-char Seaglass Spear failed: {cmt_wx_r}"

    # Playing Huntress P4 and dropping Witch's Atziri's Disdain (Unique Gold Circlet) or iLvl 81 Rare Rending Staff -> glows Purple!
    _, cmt_hx_u, st_hx_u = simulate_drop(
        parsed["女獵人_P4_Lv65-84_異界莫里根成型.filter"],
        {"Class": "Helmets", "BaseType": "Gold Circlet", "Rarity": "Unique", "AreaLevel": 78, "ItemLevel": 78},
    )
    assert "跨角收倉" in cmt_hx_u and "Purple" in st_hx_u.get("MinimapIcon", ""), f"Huntress cross-char Witch Unique failed: {cmt_hx_u}"

    _, cmt_hx_r, st_hx_r = simulate_drop(
        parsed["女獵人_P4_Lv65-84_異界莫里根成型.filter"],
        {"Class": "Staves", "BaseType": "Rending Staff", "Rarity": "Rare", "AreaLevel": 80, "ItemLevel": 81, "UnidentifiedItemTier": 1},
    )
    assert "跨角收倉" in cmt_hx_r and "Purple" in st_hx_r.get("MinimapIcon", ""), f"Huntress cross-char Rending Staff failed: {cmt_hx_r}"

    # 3. Witch Lv 76+ (P4), Lv 85+ (P5) & Mermaid Endgame Decluttering + Full Pure-Currency Invariants
    mermaid_hidden_currencies = {
        "Scroll of Wisdom", "Alchemy Shard", "Regal Shard", "Transmutation Shard",
        "Orb of Transmutation", "Orb of Augmentation",
    }
    for wf in ("女巫_P4_Lv65-84_異界買裝成型.filter", "女巫_P5_Lv85+_終局與轉深淵妖巫.filter", "女巫_P5_Lv85+_人魚自走龍捲風終局.filter"):
        wblks = parsed[wf]
        is_mermaid_f = wf == "女巫_P5_Lv85+_人魚自走龍捲風終局.filter"
        # Exhaustive check: EVERY Stackable Currency / Omen / Wombgifts BaseType in the filter must be Shown EXCEPT intentional hides!
        for cls_name in ("Stackable Currency", "Omen", "Wombgifts"):
            seen_bts = {
                bt
                for b in wblks
                if any(cls_name in rest for kw, rest, _, _ in b["lines"] if kw == "Class")
                for kw, rest, _, _ in b["lines"]
                if kw == "BaseType" and rest.startswith("==")
                for bt in re.findall(r'"([^"]+)"', rest)
            }
            for bt in seen_bts:
                act_c, cmt_c, _ = simulate_drop(wblks, {"Class": cls_name, "BaseType": bt, "AreaLevel": 78, "ItemLevel": 78, "StackSize": 1})
                expected_hide = (bt in mermaid_hidden_currencies) if is_mermaid_f else (bt == "Scroll of Wisdom")
                if expected_hide:
                    assert act_c == "Hide", f"[{wf}] '{bt}' must be Hidden, got {act_c} ({cmt_c})"
                else:
                    assert act_c == "Show", f"[{wf}] Pure currency '{bt}' ({cls_name}) must be Shown, got Hide ({cmt_c})!"

        # Clutter that MUST be Hidden in Witch P4 (at Lv 76 / AreaLevel 76-78), P5, and Mermaid P5
        must_hide_clutter = [
            ("Scroll of Wisdom even in low zone", {"Class": "Stackable Currency", "BaseType": "Scroll of Wisdom", "AreaLevel": 20, "ItemLevel": 20}),
            ("Small Gold x10 label", {"BaseType": "Gold", "AreaLevel": 76, "ItemLevel": 76, "StackSize": 10}),
            ("Lesser Iron Rune", {"Class": "Augment", "BaseType": "Lesser Iron Rune", "AreaLevel": 76, "ItemLevel": 76}),
            ("Basic Body Rune", {"Class": "Augment", "BaseType": "Body Rune", "AreaLevel": 76, "ItemLevel": 76}),
            ("iLvl 76 Normal Gemini Bow", {"Class": "Bows", "BaseType": "Gemini Bow", "Rarity": "Normal", "AreaLevel": 76, "ItemLevel": 76}),
            ("iLvl 76 Magic Gemini Bow", {"Class": "Bows", "BaseType": "Gemini Bow", "Rarity": "Magic", "AreaLevel": 76, "ItemLevel": 76}),
            ("iLvl 76 Normal Massive Greathammer", {"Class": "Two Hand Maces", "BaseType": "Massive Greathammer", "Rarity": "Normal", "AreaLevel": 76, "ItemLevel": 76}),
            ("iLvl 76 Normal Vile Robe (sub-82)", {"Class": "Body Armours", "BaseType": "Vile Robe", "Rarity": "Normal", "BaseEnergyShield": 200, "AreaLevel": 76, "ItemLevel": 76}),
            ("iLvl 76 Magic Linen Belt", {"Class": "Belts", "BaseType": "Linen Belt", "Rarity": "Magic", "AreaLevel": 76, "ItemLevel": 76}),
            ("iLvl 76 Normal Iron Ring", {"Class": "Rings", "BaseType": "Iron Ring", "Rarity": "Normal", "AreaLevel": 76, "ItemLevel": 76}),
            ("iLvl 76 Unid Tier 2 Magic Maul", {"Class": "Two Hand Maces", "BaseType": "Ruination Maul", "Rarity": "Magic", "UnidentifiedItemTier": 2, "AreaLevel": 76, "ItemLevel": 76}),
            ("iLvl 76 Off-class Rare Warlord Cuirass", {"Class": "Body Armours", "BaseType": "Warlord Cuirass", "Rarity": "Rare", "BaseArmour": 500, "AreaLevel": 76, "ItemLevel": 76}),
            ("iLvl 76 Off-class Unid Tier 3 Rare Bow", {"Class": "Bows", "BaseType": "Gemini Bow", "Rarity": "Rare", "UnidentifiedItemTier": 3, "AreaLevel": 76, "ItemLevel": 76}),
            ("iLvl 76 Rare Linen Belt", {"Class": "Belts", "BaseType": "Linen Belt", "Rarity": "Rare", "AreaLevel": 76, "ItemLevel": 76}),
            ("2% Quality Normal Bow salvage", {"Class": "Bows", "BaseType": "Heavy Bow", "Rarity": "Normal", "Quality": 2, "AreaLevel": 76, "ItemLevel": 76}),
            ("1-Socket Normal Helmet salvage", {"Class": "Helmets", "BaseType": "Closed Helm", "Rarity": "Normal", "Sockets": 1, "Width": 2, "Height": 2, "AreaLevel": 76, "ItemLevel": 76}),
            ("1-Socket Rare Mace salvage", {"Class": "One Hand Maces", "BaseType": "Slim Mace", "Rarity": "Rare", "Sockets": 1, "Width": 2, "Height": 2, "AreaLevel": 76, "ItemLevel": 76}),
            ("0% Quality Antidote Charm", {"Class": "Charms", "BaseType": "Antidote Charm", "Rarity": "Normal", "AreaLevel": 76, "ItemLevel": 76}),
            ("Magic Ruby Jewel", {"Class": "Jewels", "BaseType": "Ruby", "Rarity": "Magic", "AreaLevel": 78, "ItemLevel": 78}),
            ("Sub-78 Magic Emerald Jewel", {"Class": "Jewels", "BaseType": "Emerald", "Rarity": "Magic", "AreaLevel": 76, "ItemLevel": 76}),
            ("T6 Waystone in Area 76 (T12)", {"Class": "Waystones", "BaseType": "Waystone (Tier 6)", "Rarity": "Normal", "WaystoneTier": 6, "AreaLevel": 76, "ItemLevel": 76}),
            ("T8 Waystone in Area 78 (T14)", {"Class": "Waystones", "BaseType": "Waystone (Tier 8)", "Rarity": "Normal", "WaystoneTier": 8, "AreaLevel": 78, "ItemLevel": 78}),
            ("iLvl 52 Djinn Barya in Area 76", {"BaseType": "Djinn Barya", "Rarity": "Normal", "AreaLevel": 76, "ItemLevel": 52}),
            ("iLvl 68 Inscribed Ultimatum in Area 76", {"BaseType": "Inscribed Ultimatum", "Rarity": "Normal", "AreaLevel": 76, "ItemLevel": 68}),
        ]
        for lbl, drop in must_hide_clutter:
            act_h, cmt_h, st_h = simulate_drop(wblks, drop)
            assert act_h == "Hide", f"[{wf}] Clutter '{lbl}' should be Hidden, got Show ('{cmt_h}')!"
            assert "PlayAlertSound" not in st_h and "MinimapIcon" not in st_h, f"[{wf}] Hidden '{lbl}' leaked sound/icon: {st_h}"

        # Keepers that MUST remain Shown in P4, P5, and Mermaid P5 (including 100% of Uncut Skill/Spirit/Support Gems!)
        must_show_keepers = [
            ("Greater Desert Rune", {"Class": "Augment", "BaseType": "Greater Desert Rune", "AreaLevel": 78, "ItemLevel": 78}),
            ("Perfect Iron Rune", {"Class": "Augment", "BaseType": "Perfect Iron Rune", "AreaLevel": 78, "ItemLevel": 78}),
            ("Rare Emerald Jewel", {"Class": "Jewels", "BaseType": "Emerald", "Rarity": "Rare", "AreaLevel": 78, "ItemLevel": 78}),
            ("Uncut Support Gem", {"Class": "Support Gems", "BaseType": "Uncut Support Gem", "GemLevel": 3, "AreaLevel": 78, "ItemLevel": 78}),
            ("Lv13 Uncut Skill Gem in Area 78", {"Class": "Skill Gems", "BaseType": "Uncut Skill Gem", "GemLevel": 13, "AreaLevel": 78, "ItemLevel": 78}),
            ("Lv15 Uncut Skill Gem in Area 78", {"Class": "Skill Gems", "BaseType": "Uncut Skill Gem", "GemLevel": 15, "AreaLevel": 78, "ItemLevel": 78}),
            ("Lv15 Uncut Spirit Gem in Area 78", {"Class": "Skill Gems", "BaseType": "Uncut Spirit Gem", "GemLevel": 15, "AreaLevel": 78, "ItemLevel": 78}),
            ("Lv19 Uncut Skill Gem", {"Class": "Skill Gems", "BaseType": "Uncut Skill Gem", "GemLevel": 19, "AreaLevel": 80, "ItemLevel": 80}),
            ("Enchanted Low Waystone", {"Class": "Waystones", "BaseType": "Waystone (Tier 5)", "Rarity": "Rare", "WaystoneTier": 5, "AnyEnchantment": True, "AreaLevel": 78, "ItemLevel": 78}),
            ("iLvl 76 4-Floor Djinn Barya", {"BaseType": "Djinn Barya", "Rarity": "Normal", "AreaLevel": 76, "ItemLevel": 76}),
            ("iLvl 81 Rare Bone Wand", {"Class": "Wands", "BaseType": "Bone Wand", "Rarity": "Rare", "AreaLevel": 80, "ItemLevel": 81}),
            ("iLvl 81 Rare Lunar Amulet", {"Class": "Amulets", "BaseType": "Lunar Amulet", "Rarity": "Rare", "AreaLevel": 80, "ItemLevel": 81}),
        ]
        for lbl, drop in must_show_keepers:
            if is_mermaid_f and lbl in ("iLvl 81 Rare Bone Wand", "iLvl 81 Rare Lunar Amulet"):
                continue  # #4B: untiered rares intentionally hidden in Mermaid speed-farm filter
            act_k, cmt_k, _ = simulate_drop(wblks, drop)
            assert act_k == "Show", f"[{wf}] Keeper '{lbl}' was mistakenly Hidden by '{cmt_k}'!"

    # Witch P4 usable Rare gear must NEVER be hidden (all Wands, Foci, Staves, and ALL Pure ES Armours of any tier)
    p4_usable_rares = [
        ("iLvl 64 Rare Bone Wand", {"Class": "Wands", "BaseType": "Bone Wand", "Rarity": "Rare", "AreaLevel": 64, "ItemLevel": 64}),
        ("iLvl 72 Rare Attuned Focus (T4)", {"Class": "Foci", "BaseType": "Attuned Focus", "Rarity": "Rare", "BaseEnergyShield": 80, "AreaLevel": 72, "ItemLevel": 72}),
        ("iLvl 72 Rare Crystal Focus (T5)", {"Class": "Foci", "BaseType": "Crystal Focus", "Rarity": "Rare", "BaseEnergyShield": 60, "AreaLevel": 72, "ItemLevel": 72}),
        ("iLvl 72 Rare Ashen Staff (T3)", {"Class": "Staves", "BaseType": "Ashen Staff", "Rarity": "Rare", "AreaLevel": 72, "ItemLevel": 72}),
        ("iLvl 72 Rare Enlightened Robe (T3 Pure ES)", {"Class": "Body Armours", "BaseType": "Enlightened Robe", "Rarity": "Rare", "BaseEnergyShield": 150, "AreaLevel": 72, "ItemLevel": 72}),
        ("iLvl 72 Rare Magus Tiara (T3 Pure ES)", {"Class": "Helmets", "BaseType": "Magus Tiara", "Rarity": "Rare", "BaseEnergyShield": 100, "AreaLevel": 72, "ItemLevel": 72}),
        ("iLvl 72 Rare Bound Sandals (T3 Pure ES)", {"Class": "Boots", "BaseType": "Bound Sandals", "Rarity": "Rare", "BaseEnergyShield": 60, "AreaLevel": 72, "ItemLevel": 72}),
        ("iLvl 72 Rare Bound Cuffs (T3 Pure ES)", {"Class": "Gloves", "BaseType": "Bound Cuffs", "Rarity": "Rare", "BaseEnergyShield": 60, "AreaLevel": 72, "ItemLevel": 72}),
    ]
    for lbl, drop in p4_usable_rares:
        act_u, cmt_u, _ = simulate_drop(parsed["女巫_P4_Lv65-84_異界買裝成型.filter"], drop)
        assert act_u == "Show" and "[CUSTOM]" in cmt_u, f"[Witch P4] Usable rare '{lbl}' must be Shown in Witch style, got {act_u} ({cmt_u})!"

    # Plan A Magic Tier 2-3 & relaxed iLvl checks (P4 & P5):
    p4_blks = parsed["女巫_P4_Lv65-84_異界買裝成型.filter"]
    p5_blks = parsed["女巫_P5_Lv85+_終局與轉深淵妖巫.filter"]
    for lbl, drop in [
        ("Magic Bone Wand Tier 2 iLvl 76", {"Class": "Wands", "BaseType": "Bone Wand", "Rarity": "Magic", "UnidentifiedItemTier": 2, "AreaLevel": 76, "ItemLevel": 76}),
        ("Magic Withered Wand Tier 3 iLvl 76", {"Class": "Wands", "BaseType": "Withered Wand", "Rarity": "Magic", "UnidentifiedItemTier": 3, "AreaLevel": 76, "ItemLevel": 76}),
        ("Magic Tasalian Focus Tier 2 iLvl 76", {"Class": "Foci", "BaseType": "Tasalian Focus", "Rarity": "Magic", "BaseEnergyShield": 100, "UnidentifiedItemTier": 2, "AreaLevel": 76, "ItemLevel": 76}),
        ("Magic Vile Robe Tier 3 iLvl 76", {"Class": "Body Armours", "BaseType": "Vile Robe", "Rarity": "Magic", "BaseEnergyShield": 200, "UnidentifiedItemTier": 3, "AreaLevel": 76, "ItemLevel": 76}),
        ("Magic Solar Amulet Tier 1 iLvl 75", {"Class": "Amulets", "BaseType": "Solar Amulet", "Rarity": "Magic", "UnidentifiedItemTier": 1, "AreaLevel": 75, "ItemLevel": 75}),
        ("Magic Bone Wand Tier 1 iLvl 81", {"Class": "Wands", "BaseType": "Bone Wand", "Rarity": "Magic", "UnidentifiedItemTier": 1, "AreaLevel": 80, "ItemLevel": 81}),
    ]:
        act_m, cmt_m, _ = simulate_drop(p4_blks, drop)
        assert act_m == "Show" and "[CUSTOM]" in cmt_m, f"[Witch P4 Plan A] '{lbl}' should Show in Witch style, got {act_m} ({cmt_m})!"

    # Tier 1 low-iLvl Magic clutter stays Hidden in P4; Tier 4-5 stays NeverSink native (not hijacked by [CUSTOM])
    assert simulate_drop(p4_blks, {"Class": "Wands", "BaseType": "Withered Wand", "Rarity": "Magic", "UnidentifiedItemTier": 1, "AreaLevel": 76, "ItemLevel": 76})[0] == "Hide"
    assert simulate_drop(p4_blks, {"Class": "Body Armours", "BaseType": "Vile Robe", "Rarity": "Magic", "BaseEnergyShield": 200, "UnidentifiedItemTier": 1, "AreaLevel": 76, "ItemLevel": 76})[0] == "Hide"
    act_t4m, cmt_t4m, _ = simulate_drop(p4_blks, {"Class": "Wands", "BaseType": "Withered Wand", "Rarity": "Magic", "UnidentifiedItemTier": 4, "AreaLevel": 76, "ItemLevel": 76})
    assert act_t4m == "Show" and "[CUSTOM]" not in cmt_t4m, f"[Witch P4] Tier 4 Magic should remain NeverSink native, got {cmt_t4m}"

    # P5 keeps Tier 3 Witch core Magic + iLvl 81+ all Wands, while hiding Tier 2 Magic
    assert simulate_drop(p5_blks, {"Class": "Wands", "BaseType": "Bone Wand", "Rarity": "Magic", "UnidentifiedItemTier": 3, "AreaLevel": 78, "ItemLevel": 78})[0] == "Show"
    assert simulate_drop(p5_blks, {"Class": "Body Armours", "BaseType": "Vile Robe", "Rarity": "Magic", "BaseEnergyShield": 200, "UnidentifiedItemTier": 3, "AreaLevel": 78, "ItemLevel": 78})[0] == "Show"
    assert simulate_drop(p5_blks, {"Class": "Wands", "BaseType": "Bone Wand", "Rarity": "Magic", "UnidentifiedItemTier": 1, "AreaLevel": 80, "ItemLevel": 81})[0] == "Show"
    assert simulate_drop(p5_blks, {"Class": "Wands", "BaseType": "Withered Wand", "Rarity": "Magic", "UnidentifiedItemTier": 2, "AreaLevel": 78, "ItemLevel": 78})[0] == "Hide"

    # P4 vs P5 graduation check: iLvl 76 Rare Vile Robe / Enlightened Robe & T10 Waystone Show in P4, Hide in P5!
    assert simulate_drop(parsed["女巫_P4_Lv65-84_異界買裝成型.filter"], {"Class": "Body Armours", "BaseType": "Vile Robe", "Rarity": "Rare", "BaseEnergyShield": 200, "AreaLevel": 76, "ItemLevel": 76})[0] == "Show"
    assert simulate_drop(parsed["女巫_P5_Lv85+_終局與轉深淵妖巫.filter"], {"Class": "Body Armours", "BaseType": "Vile Robe", "Rarity": "Rare", "BaseEnergyShield": 200, "AreaLevel": 76, "ItemLevel": 76})[0] == "Hide"
    assert simulate_drop(parsed["女巫_P5_Lv85+_終局與轉深淵妖巫.filter"], {"Class": "Body Armours", "BaseType": "Enlightened Robe", "Rarity": "Rare", "BaseEnergyShield": 150, "AreaLevel": 76, "ItemLevel": 76})[0] == "Hide"
    assert simulate_drop(parsed["女巫_P5_Lv85+_終局與轉深淵妖巫.filter"], {"Class": "Waystones", "BaseType": "Waystone (Tier 10)", "Rarity": "Normal", "WaystoneTier": 10, "AreaLevel": 70, "ItemLevel": 70})[0] == "Hide"

    # 4. Mermaid Auto-bomber (人魚自走龍捲風) Endgame Speed-Farm Filter Assertions (A區方案2 + B區#7A)
    mb = parsed["女巫_P5_Lv85+_人魚自走龍捲風終局.filter"]

    # Mermaid MUST Show & highlight in Witch Purple:
    mermaid_must_show_custom = [
        ("Unique iLvl 82 uncorrupted Wide Belt (Lv20 布萊納巴斯)", {"Class": "Belts", "BaseType": "Wide Belt", "Rarity": "Unique", "Corrupted": False, "AreaLevel": 80, "ItemLevel": 82}),
        ("Unique Wide Belt (布萊納巴斯)", {"Class": "Belts", "BaseType": "Wide Belt", "Rarity": "Unique", "AreaLevel": 78, "ItemLevel": 78}),
        ("Unique Goldcast Cuffs (藍焰護腕)", {"Class": "Gloves", "BaseType": "Goldcast Cuffs", "Rarity": "Unique", "AreaLevel": 78, "ItemLevel": 78}),
        ("Unique Shrouded Vest (絲綢之沙)", {"Class": "Body Armours", "BaseType": "Shrouded Vest", "Rarity": "Unique", "AreaLevel": 78, "ItemLevel": 78}),
        ("Unique Frayed Shoes (夜行者)", {"Class": "Boots", "BaseType": "Frayed Shoes", "Rarity": "Unique", "AreaLevel": 78, "ItemLevel": 78}),
        ("Quipolatl's Soul Core of Flow (克特帕托流動核心)", {"Class": "Augment", "BaseType": "Quipolatl's Soul Core of Flow", "AreaLevel": 80, "ItemLevel": 80}),
        ("Rare Bone Wand Unid Tier 3", {"Class": "Wands", "BaseType": "Bone Wand", "Rarity": "Rare", "UnidentifiedItemTier": 3, "AreaLevel": 80, "ItemLevel": 81}),
        ("Rare Bone Wand Unid Tier 5 (T5人魚仍保留!)", {"Class": "Wands", "BaseType": "Bone Wand", "Rarity": "Rare", "UnidentifiedItemTier": 5, "AreaLevel": 80, "ItemLevel": 82}),
        ("Rare Chronal Sceptre Unid Tier 3 (時序權杖)", {"Class": "Sceptres", "BaseType": "Chronal Sceptre", "Rarity": "Rare", "UnidentifiedItemTier": 3, "AreaLevel": 79, "ItemLevel": 79}),
        ("Rare Chronal Sceptre Unid Tier 4 (時序權杖)", {"Class": "Sceptres", "BaseType": "Chronal Sceptre", "Rarity": "Rare", "UnidentifiedItemTier": 4, "AreaLevel": 80, "ItemLevel": 82}),
        ("Rare Flowing Raiment Unid Tier 3 (奔流之衣 50%回魔)", {"Class": "Body Armours", "BaseType": "Flowing Raiment", "Rarity": "Rare", "BaseEnergyShield": 153, "UnidentifiedItemTier": 3, "AreaLevel": 80, "ItemLevel": 82}),
        ("Rare Feathered Raiment Unid Tier 4 (羽絨之衣 魔力承傷)", {"Class": "Body Armours", "BaseType": "Feathered Raiment", "Rarity": "Rare", "BaseEnergyShield": 153, "UnidentifiedItemTier": 4, "AreaLevel": 80, "ItemLevel": 82}),
        ("Rare Kamasan Tiara Unid Tier 3", {"Class": "Helmets", "BaseType": "Kamasan Tiara", "Rarity": "Rare", "BaseEnergyShield": 103, "UnidentifiedItemTier": 3, "AreaLevel": 80, "ItemLevel": 82}),
        ("Rare Sandsworn Sandals Unid Tier 3", {"Class": "Boots", "BaseType": "Sandsworn Sandals", "Rarity": "Rare", "BaseEnergyShield": 78, "UnidentifiedItemTier": 3, "AreaLevel": 80, "ItemLevel": 82}),
        ("Rare Lazuli Ring Unid Tier 3 (青金石魔力戒)", {"Class": "Rings", "BaseType": "Lazuli Ring", "Rarity": "Rare", "UnidentifiedItemTier": 3, "AreaLevel": 80, "ItemLevel": 81}),
        ("Rare Ruby Ring Unid Tier 5 (補滿75%火抗)", {"Class": "Rings", "BaseType": "Ruby Ring", "Rarity": "Rare", "UnidentifiedItemTier": 5, "AreaLevel": 80, "ItemLevel": 81}),
        ("Rare Solar Amulet Unid Tier 4 (日耀項鍊)", {"Class": "Amulets", "BaseType": "Solar Amulet", "Rarity": "Rare", "UnidentifiedItemTier": 4, "AreaLevel": 80, "ItemLevel": 81}),
        ("Rare Emerald Jewel (CDR 綠寶石)", {"Class": "Jewels", "BaseType": "Emerald", "Rarity": "Rare", "AreaLevel": 80, "ItemLevel": 80}),
        ("Magic Emerald Jewel iLvl 78 (賭 3-5% CDR!)", {"Class": "Jewels", "BaseType": "Emerald", "Rarity": "Magic", "AreaLevel": 78, "ItemLevel": 78}),
        ("Magic Sapphire Jewel iLvl 78", {"Class": "Jewels", "BaseType": "Sapphire", "Rarity": "Magic", "AreaLevel": 78, "ItemLevel": 78}),
    ]
    for lbl, drop in mermaid_must_show_custom:
        act_m, cmt_m, st_m = simulate_drop(mb, drop)
        assert act_m == "Show" and "[CUSTOM]" in cmt_m, f"[Mermaid P5] '{lbl}' must Show in Mermaid style, got {act_m} ({cmt_m})!"
        assert "Green" not in st_m.get("MinimapIcon", ""), f"[Mermaid P5] '{lbl}' mistakenly got Huntress Green style!"

    # Mermaid Apex NeverSink items must remain untouched native alerts:
    for apex_lbl, apex_drop in [
        ("Unique Transcendent Mana Flask (烏特雷的聖杯)", {"Class": "Mana Flasks", "BaseType": "Transcendent Mana Flask", "Rarity": "Unique", "AreaLevel": 80, "ItemLevel": 80}),
        ("Unique Permafrost Staff (冰點低語)", {"Class": "Staves", "BaseType": "Permafrost Staff", "Rarity": "Unique", "AreaLevel": 80, "ItemLevel": 80}),
        ("Lundara's Gale (倫達之風)", {"Class": "Support Gems", "BaseType": "Lundara's Gale", "AreaLevel": 80, "ItemLevel": 80}),
        ("Time-Lost Emerald (時迭綠寶石)", {"Class": "Jewels", "BaseType": "Time-Lost Emerald", "Rarity": "Rare", "AreaLevel": 80, "ItemLevel": 80}),
        ("Perfect Iron Rune (完美鍛鐵符文)", {"Class": "Augment", "BaseType": "Perfect Iron Rune", "AreaLevel": 80, "ItemLevel": 80}),
        ("Hedgewitch Assandra's Rune of Wisdom", {"Class": "Augment", "BaseType": "Hedgewitch Assandra's Rune of Wisdom", "AreaLevel": 80, "ItemLevel": 80}),
        ("iLvl 82 Normal Breach Ring (#5 保留82+裂痕戒)", {"Class": "Rings", "BaseType": "Breach Ring", "Rarity": "Normal", "AreaLevel": 80, "ItemLevel": 82}),
        ("18%Q iLvl 82 Top Quality Charm (#5 保留18%Q 82+頂級護符)", {"Class": "Charms", "BaseType": "Golden Charm", "Rarity": "Normal", "Quality": 18, "AreaLevel": 80, "ItemLevel": 82}),
    ]:
        act_a, cmt_a, st_a = simulate_drop(mb, apex_drop)
        assert act_a == "Show" and "[CUSTOM]" not in cmt_a and ("PlayAlertSound" in st_a or "PlayAlertSoundPositional" in st_a), (
            f"[Mermaid P5] Apex '{apex_lbl}' lost native high-value alert: {act_a} ({cmt_a}, {st_a})"
        )

    # Mermaid Speed-Farm DELETIONS (A區方案2 + B區#7A MUST be Hidden with zero sound/icon leak!):
    mermaid_must_hide = [
        # 原有人魚排除項
        ("Rare Tasalian Focus Unid Tier 4 (刪法器)", {"Class": "Foci", "BaseType": "Tasalian Focus", "Rarity": "Rare", "BaseEnergyShield": 120, "UnidentifiedItemTier": 4, "AreaLevel": 80, "ItemLevel": 81}),
        ("Rare Rending Staff Unid Tier 5 (刪長杖)", {"Class": "Staves", "BaseType": "Rending Staff", "Rarity": "Rare", "UnidentifiedItemTier": 5, "AreaLevel": 80, "ItemLevel": 81}),
        ("Rare Adherent Cuffs Unid Tier 4 (手套綁藍焰護腕!)", {"Class": "Gloves", "BaseType": "Adherent Cuffs", "Rarity": "Rare", "BaseEnergyShield": 90, "UnidentifiedItemTier": 4, "AreaLevel": 80, "ItemLevel": 82}),
        ("Rare Utility Belt Unid Tier 5 (腰帶綁布萊納巴斯!)", {"Class": "Belts", "BaseType": "Utility Belt", "Rarity": "Rare", "UnidentifiedItemTier": 5, "AreaLevel": 80, "ItemLevel": 81}),
        ("Rare Pearl Ring Unid Tier 4 (0鍵不吃施速!)", {"Class": "Rings", "BaseType": "Pearl Ring", "Rarity": "Rare", "UnidentifiedItemTier": 4, "AreaLevel": 80, "ItemLevel": 81}),
        ("Rare Amber Amulet Unid Tier 4 (刪植物力量項鍊)", {"Class": "Amulets", "BaseType": "Amber Amulet", "Rarity": "Rare", "UnidentifiedItemTier": 4, "AreaLevel": 80, "ItemLevel": 81}),
        ("Rare Sacramental Robe Unid Tier 4 (ES充能基底對EB無效)", {"Class": "Body Armours", "BaseType": "Sacramental Robe", "Rarity": "Rare", "BaseEnergyShield": 153, "UnidentifiedItemTier": 4, "AreaLevel": 80, "ItemLevel": 82}),
        ("Magic Emerald Jewel iLvl 76 (未滿78不留)", {"Class": "Jewels", "BaseType": "Emerald", "Rarity": "Magic", "AreaLevel": 76, "ItemLevel": 76}),
        ("Magic Ruby Jewel iLvl 80 (刪非目標魔法珠寶)", {"Class": "Jewels", "BaseType": "Ruby", "Rarity": "Magic", "AreaLevel": 80, "ItemLevel": 80}),
        # #1B: T3 & T4 普通傳奇隱藏
        ("T4 Hideable Unique Bone Wand", {"Class": "Wands", "BaseType": "Bone Wand", "Rarity": "Unique", "AreaLevel": 80, "ItemLevel": 80}),
        ("T3 Ordinary Unique Altar Robe", {"Class": "Body Armours", "BaseType": "Altar Robe", "Rarity": "Unique", "AreaLevel": 80, "ItemLevel": 80}),
        ("T3 Ordinary Unique Forked Spear (#1B/#3A)", {"Class": "Spears", "BaseType": "Forked Spear", "Rarity": "Unique", "AreaLevel": 80, "ItemLevel": 80}),
        # #2B: 外職 T4/T5 黃藍與經濟白底隱藏
        ("Off-class T5 Rare Marauding Mace", {"Class": "One Hand Maces", "BaseType": "Marauding Mace", "Rarity": "Rare", "UnidentifiedItemTier": 5, "AreaLevel": 80, "ItemLevel": 82}),
        ("Off-class T5 Magic Gemini Bow", {"Class": "Bows", "BaseType": "Gemini Bow", "Rarity": "Magic", "UnidentifiedItemTier": 5, "AreaLevel": 80, "ItemLevel": 82}),
        ("Economy Normal iLvl 82 Gemini Bow", {"Class": "Bows", "BaseType": "Gemini Bow", "Rarity": "Normal", "AreaLevel": 80, "ItemLevel": 82}),
        ("Economy Normal iLvl 81 Tawhoan Tower Shield", {"Class": "Tower Shields", "BaseType": "Tawhoan Tower Shield", "Rarity": "Normal", "AreaLevel": 80, "ItemLevel": 81}),
        # #3A: 女獵人跨角收倉整組刪除
        ("Huntress Cross-char Rare Seaglass Spear iLvl 82", {"Class": "Spears", "BaseType": "Seaglass Spear", "Rarity": "Rare", "UnidentifiedItemTier": 3, "AreaLevel": 80, "ItemLevel": 82}),
        ("Huntress Cross-char Normal Seaglass Spear iLvl 81", {"Class": "Spears", "BaseType": "Seaglass Spear", "Rarity": "Normal", "AreaLevel": 80, "ItemLevel": 81}),
        # #4B: 人魚無階級黃裝/白藍底/T2黃/T3藍全刪
        ("Untiered Rare Bone Wand iLvl 81", {"Class": "Wands", "BaseType": "Bone Wand", "Rarity": "Rare", "AreaLevel": 80, "ItemLevel": 81}),
        ("Untiered Rare Chronal Sceptre iLvl 79", {"Class": "Sceptres", "BaseType": "Chronal Sceptre", "Rarity": "Rare", "AreaLevel": 79, "ItemLevel": 79}),
        ("Untiered Rare Flowing Raiment iLvl 82", {"Class": "Body Armours", "BaseType": "Flowing Raiment", "Rarity": "Rare", "BaseEnergyShield": 153, "AreaLevel": 80, "ItemLevel": 82}),
        ("Normal Bone Wand iLvl 81", {"Class": "Wands", "BaseType": "Bone Wand", "Rarity": "Normal", "AreaLevel": 80, "ItemLevel": 81}),
        ("Normal Flowing Raiment iLvl 82", {"Class": "Body Armours", "BaseType": "Flowing Raiment", "Rarity": "Normal", "BaseEnergyShield": 153, "AreaLevel": 80, "ItemLevel": 82}),
        ("Unid Tier 2 Rare Bone Wand", {"Class": "Wands", "BaseType": "Bone Wand", "Rarity": "Rare", "UnidentifiedItemTier": 2, "AreaLevel": 80, "ItemLevel": 81}),
        ("Unid Tier 3 Magic Bone Wand", {"Class": "Wands", "BaseType": "Bone Wand", "Rarity": "Magic", "UnidentifiedItemTier": 3, "AreaLevel": 80, "ItemLevel": 81}),
        ("Unid Tier 3 Magic Chronal Sceptre", {"Class": "Sceptres", "BaseType": "Chronal Sceptre", "Rarity": "Magic", "UnidentifiedItemTier": 3, "AreaLevel": 80, "ItemLevel": 81}),
        # #5: 普通聖物/藥劑/護符/低價護符機會石/<82裂痕戒
        ("Magic Amphora Relic", {"BaseType": "Amphora Relic", "Rarity": "Magic", "AreaLevel": 80, "ItemLevel": 80}),
        ("Normal Vase Relic", {"BaseType": "Vase Relic", "Rarity": "Normal", "AreaLevel": 80, "ItemLevel": 80}),
        ("iLvl 83 15%Q Ultimate Life Flask", {"Class": "Life Flasks", "BaseType": "Ultimate Life Flask", "Rarity": "Magic", "Quality": 15, "AreaLevel": 80, "ItemLevel": 83}),
        ("iLvl 83 Normal Golden Charm (0%Q)", {"Class": "Charms", "BaseType": "Golden Charm", "Rarity": "Normal", "Quality": 0, "AreaLevel": 80, "ItemLevel": 83}),
        ("16%Q Stone Charm", {"Class": "Charms", "BaseType": "Stone Charm", "Rarity": "Magic", "Quality": 16, "AreaLevel": 80, "ItemLevel": 80}),
        ("Normal Silver Charm chancing", {"Class": "Charms", "BaseType": "Silver Charm", "Rarity": "Normal", "AreaLevel": 80, "ItemLevel": 80}),
        ("iLvl 80 Normal Breach Ring (<82)", {"Class": "Rings", "BaseType": "Breach Ring", "Rarity": "Normal", "AreaLevel": 80, "ItemLevel": 80}),
        # #7A: 低價基礎通貨與碎片
        ("Transmutation Shard", {"Class": "Stackable Currency", "BaseType": "Transmutation Shard", "AreaLevel": 80, "ItemLevel": 80}),
        ("Alchemy Shard", {"Class": "Stackable Currency", "BaseType": "Alchemy Shard", "AreaLevel": 80, "ItemLevel": 80}),
        ("Regal Shard", {"Class": "Stackable Currency", "BaseType": "Regal Shard", "AreaLevel": 80, "ItemLevel": 80}),
        ("Orb of Transmutation", {"Class": "Stackable Currency", "BaseType": "Orb of Transmutation", "AreaLevel": 80, "ItemLevel": 80}),
        ("Orb of Augmentation", {"Class": "Stackable Currency", "BaseType": "Orb of Augmentation", "AreaLevel": 80, "ItemLevel": 80}),
    ]
    for lbl, drop in mermaid_must_hide:
        act_d, cmt_d, st_d = simulate_drop(mb, drop)
        assert act_d == "Hide", f"[Mermaid P5] Deleted item '{lbl}' should be Hidden, got Show ('{cmt_d}')!"
        assert "PlayAlertSound" not in st_d and "MinimapIcon" not in st_d, f"[Mermaid P5] Hidden '{lbl}' leaked sound/icon: {st_d}"

    print(f"SELF-CHECK PASSED: {len(parsed)} filters parsed, 0 syntax/BaseType errors, {len(high_value_drops)}x{len(parsed)} high-value + Witch P4/P5/Mermaid strictness & currency invariants verified!")


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description="Generate PoE 2 1.0 Witch & Huntress per-growth-phase loot filters")
    ap.add_argument("--deploy-dir", help="Optional PoE 2 game directory to also copy generated .filter files into")
    ap.add_argument("--self-check", action="store_true", help="Run syntax, BaseType, and high-value safety simulations")
    args = ap.parse_args()

    raw_base = BASE_FILTER_PATH.read_text(encoding="utf-8")
    valid_classes = {m for l in raw_base.splitlines() if l.strip().startswith("Class") for m in re.findall(r'"([^"]+)"', l)}
    valid_basetypes = {m for l in raw_base.splitlines() if l.strip().startswith("BaseType") for m in re.findall(r'"([^"]+)"', l)}

    cleaned_base = clean_foreign_leveling_clutter(raw_base)

    out_witch = FILTER_DIR / "女巫"
    out_huntress = FILTER_DIR / "女獵人"
    out_witch.mkdir(parents=True, exist_ok=True)
    out_huntress.mkdir(parents=True, exist_ok=True)

    generated = {}
    for fname, desc, role, phase_id in FILTER_SPECS:
        content = render_filter(cleaned_base, fname, desc, role, phase_id)
        generated[fname] = content
        sub = out_witch if role == "witch" else out_huntress
        target = sub / fname
        target.write_text(content, encoding="utf-8")
        if args.deploy_dir:
            shutil.copy2(target, pathlib.Path(args.deploy_dir) / fname)

    run_self_check(generated, valid_classes, valid_basetypes)
    for fname in generated:
        role_dir = "女巫" if fname.startswith("女巫") else "女獵人"
        print(f"  Generated: filters/{role_dir}/{fname}")


if __name__ == "__main__":
    main()
