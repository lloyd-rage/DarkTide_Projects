"""
Sanctuary Vault — Zealot (`zealot`, 83 nodes) Class Specification.

Compiled by `scripts/compile_class_vault.py zealot` into `src/data/zealot_vault.json`.
"""
from __future__ import annotations

META = {
    "displayName": "Zealot",
    "patch": "1.14.1",
    "layoutMode": "columns",
    "baseStats": {
        "health": 200,
        "toughness": 70,
        "stamina": 3,
        "critChance": 5,
        "wounds": 3,
    },
    "branchLabels": [
        {"label": "Blazing Piety", "x": 680, "y": 2565},
        {"label": "Martyrdom", "x": 1040, "y": 2565},
        {"label": "Inexorable Judgement", "x": 1400, "y": 2565},
    ],
}

EXTRA_KEYWORDS: dict[str, tuple[str, str, str, str, str]] = {
    "backstab": (
        "active_trigger",
        "Backstab / Flank",
        "Obsidian Steel",
        "#8C3B6E",
        "Backstab melee hit/kill or flanking hit against an enemy's rear arc.",
    ),
}
EXTRA_MULTIPLICATIVE: set[str] = set()
EXTRA_EFFECT_FEEDS_TRIGGER: dict[str, list[str]] = {
    "mobility_utility": ["backstab"],
}
EXTRA_KEYWORD_CAVEATS: dict[str, list[str]] = {}

# Clean up xsSplater numeric prefixes ("1 - ", "2 - ") and raw dev/reworked names
NAME_OVERRIDES: dict[int, str] = {
    0: "Zealot Base Kit (Chastise the Wicked)",
    11: "Melee Damage Boost",
    16: "Toughness Damage Reduction",
    20: "Chorus of Spiritual Fortitude",
    23: "Holy Cause",
    24: "Ecclesiarch's Call",
    26: "Redoubled Zeal",
    29: "Master-Crafted Shroudfield",
    33: "Invigorating Revelation",
    35: "Martyr's Purpose",
    38: "I Shall Not Fall",
    39: "Maniac",
    41: "Pious Cut-Throat",
    43: "Retributor's Stance",
    44: "Inebriate's Poise",
    45: "Invocation of Death",
    46: "Holy Revenant",
    48: "Stalwart",
    49: "Righteous Warrior",
    50: "Infectious Zeal",
    52: "Unrelenting Fury",
    59: "Restorative Verses",
    60: "Eternal",
    67: "Melee Damage Boost",
    69: "Perfectionist",
    71: "On the Brink",
    74: "Zealous Pilgrim",
    75: "Unquenchable Flame",
    77: "Ranged Damage Reduction",
    78: "Weapon Special Mastery",
    79: "Guardian's Retribution",
    80: "Purifying Zeal",
    82: "Death Comes Frequently",
}

# Clean up unresolved loc_ keys, PlayerAbilities.*, and Patch 1.14.1 reworked Lua descriptions
DESC_OVERRIDES: dict[int, str] = {
    0: (
        "Base Zealot Combat Ability (Chastise the Wicked, 30s cooldown): Dash forward, replenishing 50% Toughness "
        "and guaranteeing your next Melee Hit is a Critical Hit with +25% Damage and +100% Rending. "
        "Base Stats: 200 Health · 70 Toughness · 3 Stamina · 5% Base Crit Chance · 3 Wounds."
    ),
    11: "• +5% Melee Damage.",
    12: (
        "• Replenish 10% Toughness per second while firing your Ranged weapon (includes a 0.5s linger after stopping fire)."
    ),
    16: "• +5% Toughness Damage Reduction.",
    17: (
        "• +15% Toughness Damage Reduction for you and Allies in Coherency.\n"
        "• Does not stack with the same Aura from another Zealot."
    ),
    20: (
        "Channel your Holy Relic (60s cooldown), pulsing every 0.8s (5 pulses) to stagger nearby enemies:\n"
        "• Replenish 50% Toughness to self and 25% Toughness to Allies in Coherency per pulse.\n"
        "• Grant +15 Yellow Toughness per pulse (up to +75 Yellow Toughness for 10s)."
    ),
    22: (
        "Augmented Chastise the Wicked (30s cooldown): Dash forward (7m base / up to 21m aimed), replenish 50% Toughness, "
        "and gain +20% Attack Speed for 10s.\n"
        "• Your next Melee Hit is a guaranteed Critical Hit with +25% Damage and +100% Rending.\n"
        "• Grants Toughness Damage immunity and dodges attacks while dashing."
    ),
    23: (
        "• Each pulse of Chorus of Spiritual Fortitude grants +8% Toughness Damage Reduction to you and Allies in Coherency "
        "(stacks up to 5 times = +40% TDR for 10s)."
    ),
    24: (
        "• Each pulse of Chorus of Spiritual Fortitude grants +6% Damage to you and Allies in Coherency "
        "(stacks up to 5 times = +30% Damage for 10s)."
    ),
    26: "• Fury of the Faithful gains +1 Charge (2 Charges total).",
    28: (
        "Enter Stealth for 3s (30s cooldown) and gain:\n"
        "• +20% Movement Speed, +150% Backstab Damage, +150% Finesse Damage, +100% Critical Chance, and +100% Melee Rending.\n"
        "• Attacking ends Stealth."
    ),
    29: (
        "• Shroudfield duration increased by +2s (5s total).\n"
        "• Upon leaving Stealth, gain +50% Backstab Damage and -75% Threat for 5s."
    ),
    31: "• +25% Damage Reduction for 2.5 seconds after a successful Dodge.",
    33: (
        "• Shroudfield replenishes 50% Toughness.\n"
        "• Upon leaving Stealth, gain +30% Damage Resistance for 8s."
    ),
    38: "• +7.5% Toughness Damage Reduction per stack of Martyrdom (up to +37.5% at 5 missing Wounds).",
    39: "• +6% Melee Attack Speed per stack of Martyrdom (up to +30% at 5 missing Wounds).",
    43: "• Replenish 0.5% Toughness per spent stack of Momentum over its duration (up to 10% at 20 stacks).",
    44: "• Gain +3 stacks of Momentum on a successful Dodge.",
    46: (
        "While Until Death is active, damage dealt leeches Health (3x multiplier on Melee hits), "
        "healing up to 25% of your Maximum Health.\n"
        "• Triggering Until Death staggers nearby enemies."
    ),
    49: "• +10% additional Critical Hit Chance while Blazing Piety (Fury) is active (+25% total).",
    50: "• While Blazing Piety (Fury) is active, Allies in Coherency also gain +10% Critical Hit Chance.",
    51: (
        "Throw a Stunstorm Grenade (3 charges, +50% blast radius = 12m) that detonates after 1.5s, "
        "Electrocuting and staggering enemies for 8s (ignores Bulwark shields)."
    ),
    52: (
        "• Killing an Elite or Specialist within 5s of using Fury of the Faithful restores 20% Ability Cooldown "
        "(once per activation)."
    ),
    59: "• +5% Toughness Replenishment per stack of Martyrdom (up to +25% at 5 missing Wounds).",
    60: "• Inexorable Judgement (Momentum) active duration increased from 6s to 10s.",
    61: "• Applying Bleed debuffs the target to take +15% increased Damage from all sources for 5 seconds.",
    67: "• +5% Melee Damage.",
    71: "• +10% Corruption Resistance per stack of Martyrdom (up to +50% at 5 missing Wounds).",
    74: (
        "Activating your Combat Ability triggers a 4s temporary Until Death (Unkillable) window.\n"
        "• While Unkillable, gain +10% Damage and +10% Attack Speed."
    ),
    75: (
        "• While Until Death (Unkillable) is active, Melee hits apply 3 Burn stacks and Ranged hits apply 1 Burn stack "
        "(up to 12 max stacks)."
    ),
    76: (
        "• Melee Kills transfer 10% of your Ranged weapon's missing clip ammo from Reserve directly into the magazine."
    ),
    77: "• +20% Ranged Damage Reduction (reduces incoming ranged Toughness & Health damage).",
    78: "• Activating your Melee Weapon Special grants +20% Melee Damage for 5 seconds.",
    79: (
        "• Killing an enemy in Melee that was targeting an Ally replenishes 7.5% Toughness to that Ally "
        "and 5% Toughness to you."
    ),
    80: "• +15% Damage against Burning and Electrocuted enemies.",
    82: (
        "• While Until Death (Unkillable) is active, gain +5 Yellow Toughness per second "
        "(stacks up to 8 times = +40 Yellow Toughness for 5s)."
    ),
}

# Trigger -> Effect pairs for all 82 non-root nodes
# Tuple: (trigger_id, effect_id, condition, numeric_value_or_None, unit_or_None)
PAIRS: dict[int, list[tuple]] = {
    1: [
        ("crit", "bleed", "Melee Critical Hits apply Bleed stacks (up to 16 max).", None, None),
        ("target_burning", "crit_chance", "Melee hits on Bleeding enemies: +10% Crit Chance × 3 stacks (3s).", 30, "%"),
    ],
    2: [
        ("backstab", "damage_bonus", "+25% Backstab & Flanking Damage.", 25, "%"),
    ],
    3: [
        ("damage_taken", "unkillable", "Fatal damage triggers 8s Unkillable (120s cooldown).", 8, "s"),
    ],
    4: [
        ("melee_hit", "damage_bonus", "+5% Melee Damage per enemy hit by previous swing (max 5 stacks = +25%).", 25, "%"),
    ],
    5: [
        ("always_on", "damage_bonus", "+20% Damage vs Infested & Unyielding.", 20, "%"),
    ],
    6: [
        ("melee_hit", "damage_bonus", "+4% Melee Damage for 5s per Melee Hit (max 5 stacks = +20%).", 20, "%"),
    ],
    7: [
        ("blitz_grenade", "burn", "Immolation Grenade leaves 15s fire patch applying Burn.", None, None),
        ("blitz_grenade", "stagger_suppress", "Fire patch staggers and area-denies enemies.", None, None),
    ],
    8: [
        ("blitz_grenade", "damage_bonus", "Fast-throw consecrated knives (12 max, high single-target/weakspot damage).", None, None),
        ("elite_special_kill", "cooldown_reduction", "Elite/Specialist Melee Kills replenish +1 Throwing Knife.", 1, "knife"),
    ],
    9: [
        ("crit", "tdr", "+40% Toughness Damage Reduction for 4s on Critical Hit.", 40, "%"),
    ],
    10: [
        ("dodge", "toughness_replenish", "15% Toughness replenished on successful Dodge (0.5s ICD).", 15, "%"),
    ],
    11: [
        ("always_on", "damage_bonus", "+5% Melee Damage.", 5, "%"),
    ],
    12: [
        ("ranged_hit", "toughness_replenish", "10% Toughness/s while firing Ranged weapon (+0.5s linger).", 10, "%/s"),
    ],
    13: [
        ("damage_taken", "health_heal", "Heal 20% of Health Damage taken over 4s.", 20, "%"),
    ],
    14: [
        ("damage_taken", "all_dr", "-40% Damage on hits that would cross into your next Wound.", 40, "%"),
    ],
    15: [
        ("heavy_attack", "toughness_replenish", "10% Toughness replenished on Heavy Melee Kill.", 10, "%"),
    ],
    16: [
        ("always_on", "tdr", "+5% Toughness Damage Reduction.", 5, "%"),
    ],
    17: [
        ("coherency", "tdr", "+15% Toughness Damage Reduction Aura for team.", 15, "%"),
    ],
    18: [
        ("dodge", "damage_bonus", "+50% Finesse Damage (Crit/Weakspot) for 3s on Dodge.", 50, "%"),
    ],
    19: [
        ("coherency", "corruption_defense", "Cleanse 1.5 Corruption/s from current Wound for team.", 1.5, "/s"),
    ],
    20: [
        ("combat_ability", "yellow_toughness", "5 Relic pulses grant +15 Yellow Toughness each (max +75 for 10s).", 75, "flat"),
        ("combat_ability", "toughness_replenish", "Replenish 50% self / 25% team Toughness per pulse.", 50, "%"),
        ("combat_ability", "stagger_suppress", "Stagger and push back all nearby enemies on each pulse.", None, None),
    ],
    21: [
        ("damage_taken", "all_dr", "Team Health damage grants +60% Damage Reduction for 4s (8s CD).", 60, "%"),
        ("coherency", "team_utility", "Applies to you and Allies in Coherency.", None, None),
    ],
    22: [
        ("combat_ability", "attack_speed", "+20% Attack Speed for 10s after Fury of the Faithful dash.", 20, "%"),
        ("combat_ability", "crit_chance", "Next Melee Hit is a guaranteed Crit (+100% Crit Chance).", 100, "%"),
        ("combat_ability", "rending", "Next Melee Hit gains +100% Rending.", 100, "%"),
        ("combat_ability", "damage_bonus", "Next Melee Hit gains +25% Damage.", 25, "%"),
        ("combat_ability", "toughness_replenish", "Replenish 50% Toughness on dash.", 50, "%"),
    ],
    23: [
        ("combat_ability", "tdr", "+8% TDR per Chorus pulse (5 pulses = +40% TDR for 10s) for team.", 40, "%"),
    ],
    24: [
        ("combat_ability", "damage_bonus", "+6% Damage per Chorus pulse (5 pulses = +30% Damage for 10s) for team.", 30, "%"),
    ],
    25: [
        ("stagger_push", "attack_speed", "+10% Melee Attack Speed for 5s on push-attack follow-ups.", 10, "%"),
    ],
    26: [
        ("always_on", "cooldown_reduction", "Fury of the Faithful gains +1 extra Charge (2 max).", 1, "chg"),
    ],
    27: [
        ("damage_taken", "mobility_utility", "+15% Movement Speed for 2s on taking damage.", 15, "%"),
        ("always_on", "immunities", "Melee attacks cannot stun you.", None, None),
    ],
    28: [
        ("combat_ability", "mobility_utility", "3s Stealth + +20% Movement Speed (30s CD).", 20, "%"),
        ("combat_ability", "damage_bonus", "+150% Backstab & +150% Finesse Damage on stealth attack.", 150, "%"),
        ("combat_ability", "crit_chance", "+100% Critical Chance while in Shroudfield.", 100, "%"),
        ("combat_ability", "rending", "+100% Melee Rending while in Shroudfield.", 100, "%"),
    ],
    29: [
        ("combat_ability", "mobility_utility", "+2s Shroudfield duration (5s total) & -75% Threat for 5s after.", None, None),
        ("backstab", "damage_bonus", "+50% Backstab Damage for 5s upon leaving Stealth.", 50, "%"),
    ],
    30: [
        ("block", "block_stamina", "On Block Break: restore 50% Stamina (12s CD).", 50, "%"),
        ("block", "immunities", "Stun immunity on Block Break.", None, None),
    ],
    31: [
        ("dodge", "all_dr", "+25% All-Damage Reduction for 2.5s after successful Dodge.", 25, "%"),
    ],
    32: [
        ("melee_hit", "toughness_replenish", "2.5%–7.5% Toughness/s within 5m of enemies (Monstrosities count as 5).", 7.5, "%/s"),
    ],
    33: [
        ("combat_ability", "toughness_replenish", "Shroudfield replenishes 50% Toughness.", 50, "%"),
        ("combat_ability", "all_dr", "+30% All-Damage Resistance for 8s on leaving Stealth.", 30, "%"),
    ],
    34: [
        ("always_on", "attack_speed", "+10% Melee Attack Speed.", 10, "%"),
        ("always_on", "mobility_utility", "+5% Movement Speed.", 5, "%"),
    ],
    35: [
        ("health_pool", "cooldown_reduction", "Up to +50% Ability Cooldown Regen based on Missing Health (caps at 25% HP).", 50, "%"),
    ],
    36: [
        ("always_on", "team_utility", "+2 Wounds (fuels Martyrdom stacks).", 2, "wnd"),
    ],
    37: [
        ("health_pool", "damage_bonus", "+10% Melee Damage per missing Wound (max 5 = +50%).", 50, "%"),
    ],
    38: [
        ("health_pool", "tdr", "+7.5% Toughness DR per Martyrdom stack (max 5 = +37.5%).", 37.5, "%"),
    ],
    39: [
        ("health_pool", "attack_speed", "+6% Melee Attack Speed per Martyrdom stack (max 5 = +30%).", 30, "%"),
    ],
    40: [
        ("ranged_hit", "damage_bonus", "Up to +25% Close-Range Ranged Damage (falls off with distance).", 25, "%"),
    ],
    41: [
        ("backstab", "cooldown_reduction", "+75% Ability Cooldown Regen for 2s on Melee Backstab Hit.", 75, "%"),
        ("weakspot", "cooldown_reduction", "+75% Ability Cooldown Regen for 2s on Melee Weakspot Hit.", 75, "%"),
    ],
    42: [
        ("sprint", "damage_bonus", "Moving builds up to 20 Momentum; hitting spends stacks for +1% Damage/stack (+20% for 6s).", 20, "%"),
        ("sprint", "attack_speed", "Spent Momentum grants +1% Melee & Ranged Attack Speed/stack (+20% for 6s).", 20, "%"),
    ],
    43: [
        ("melee_hit", "toughness_replenish", "0.5% Toughness replenished per spent Momentum stack (up to 10%).", 10, "%"),
    ],
    44: [
        ("dodge", "mobility_utility", "+3 Momentum stacks on successful Dodge.", 3, "stk"),
    ],
    45: [
        ("crit", "cooldown_reduction", "+100% Ability Cooldown Regen for 3.25s on Melee Critical Hit.", 100, "%"),
    ],
    46: [
        ("damage_taken", "health_heal", "Damage dealt during Until Death leeches Health (3x Melee), capped at 25% Max HP.", 25, "%"),
        ("damage_taken", "stagger_suppress", "Until Death activation staggers nearby enemies.", None, None),
    ],
    47: [
        ("melee_kill", "crit_chance", "ANY enemy death within 25m (yours or allies', any damage type) builds Fury; 25 stacks → 8s +15% Critical Hit Chance.", 15, "%"),
        ("ranged_kill", "crit_chance", "Ranged, DoT, and ally kills within 25m also count toward Fury (`on_minion_death`).", None, None),
        ("crit", "crit_chance", "Critical Hits also build stacks toward Blazing Piety Fury.", None, None),
    ],
    48: [
        ("crit", "toughness_replenish", "Triggering Fury replenishes 50% Toughness + 2% Toughness/s while active.", 50, "%"),
        ("crit", "tdr", "+25% Toughness Damage Reduction while Fury is active.", 25, "%"),
    ],
    49: [
        ("crit", "crit_chance", "+10% additional Critical Hit Chance while Blazing Piety Fury is active.", 10, "%"),
    ],
    50: [
        ("coherency", "team_utility", "Allies in Coherency gain +10% Critical Hit Chance while Fury is active.", 10, "%"),
    ],
    51: [
        ("blitz_grenade", "electrocution", "Stunstorm Grenade (12m radius) Electrocutes enemies for 8s.", None, None),
        ("blitz_grenade", "stagger_suppress", "Staggers all enemies in 12m (ignores Bulwark shields).", None, None),
    ],
    52: [
        ("elite_special_kill", "cooldown_reduction", "Elite/Specialist kill within 5s of Fury of the Faithful restores 20% Cooldown.", 20, "%"),
    ],
    53: [
        ("coherency", "block_stamina", "-15% Stamina Cost & -0.15s Stamina Regen Delay Aura for team.", 15, "%"),
    ],
    54: [
        ("heavy_attack", "immunities", "Uninterruptible & Stun Immune while charging Heavy Melee Attacks.", None, None),
        ("heavy_attack", "mobility_utility", "Removes Heavy Melee Attack movement speed penalties.", None, None),
    ],
    55: [
        ("dodge", "damage_bonus", "+5% Damage for 8s on successful Dodge (max 3 stacks = +15%).", 15, "%"),
    ],
    56: [
        ("always_on", "mobility_utility", "+10% Sprint Speed.", 10, "%"),
        ("always_on", "block_stamina", "-10% Sprint Stamina Cost.", 10, "%"),
        ("sprint", "immunities", "Sprinting for 1s grants Slowdown Immunity.", None, None),
    ],
    57: [
        ("always_on", "damage_bonus", "+20% Damage vs enemies not targeting you.", 20, "%"),
    ],
    58: [
        ("damage_taken", "stagger_suppress", "Knock back melee attacker on taking a Melee Hit (8s CD).", None, None),
    ],
    59: [
        ("health_pool", "toughness_replenish", "+5% Toughness Replenishment modifier per Martyrdom stack (max +25%).", 25, "%"),
    ],
    60: [
        ("sprint", "mobility_utility", "Inexorable Judgement (Momentum) active duration increased to 10s.", 10, "s"),
    ],
    61: [
        ("target_burning", "damage_bonus", "Applying Bleed debuffs target for +15% Damage Taken from all sources (5s).", 15, "%"),
    ],
    62: [
        ("spend_stamina", "damage_bonus", "Up to +20% Melee Damage scaling with missing Stamina (max at 0 Stamina).", 20, "%"),
    ],
    63: [
        ("crit", "block_stamina", "10% Stamina replenished on Melee Critical Hit (1s CD).", 10, "%"),
    ],
    64: [
        ("revive_assist", "team_utility", "+25% Revive Speed; revived/assisted Allies gain +10% Move Speed & +15% TDR (5s).", 25, "%"),
    ],
    65: [
        ("always_on", "damage_bonus", "+15% Damage vs Elites.", 15, "%"),
    ],
    66: [
        ("weakspot", "all_dr", "+15% All-Damage Resistance for 4s after Weakspot Kill.", 15, "%"),
    ],
    67: [
        ("always_on", "damage_bonus", "+5% Melee Damage.", 5, "%"),
    ],
    68: [
        ("elite_special_kill", "damage_bonus", "+10% Damage for 5s after Elite Kill.", 10, "%"),
        ("elite_special_kill", "toughness_replenish", "15% Toughness replenished over 5s after Elite Kill.", 15, "%"),
    ],
    69: [
        ("combat_ability", "cooldown_reduction", "Stealth Kill restores 50% (Boss) / 30% (Ogryn) / 15% (other) Ability Cooldown.", 50, "%"),
    ],
    70: [
        ("backstab", "stagger_suppress", "Heavy Melee Backstab Kills heavily suppress enemies within 8m (5s CD).", None, None),
    ],
    71: [
        ("health_pool", "corruption_defense", "+10% Corruption Resistance per Martyrdom stack (max +50%).", 50, "%"),
    ],
    72: [
        ("backstab", "damage_bonus", "+50% Melee Backstab Damage (8s cooldown).", 50, "%"),
    ],
    73: [
        ("melee_hit", "damage_bonus", "+2% Damage per 2 enemies within 5m (max 5 stacks = +10%).", 10, "%"),
        ("melee_hit", "cleave_impact", "+10% Cleave per 2 enemies within 5m (max 5 stacks = +50%).", 50, "%"),
    ],
    74: [
        ("combat_ability", "unkillable", "Activating Combat Ability grants 4s temporary Until Death (Unkillable).", 4, "s"),
        ("combat_ability", "damage_bonus", "+10% Damage while Unkillable.", 10, "%"),
        ("combat_ability", "attack_speed", "+10% Attack Speed while Unkillable.", 10, "%"),
    ],
    75: [
        ("melee_hit", "burn", "While Unkillable, Melee hits apply 3 Burn stacks (max 12).", None, None),
        ("ranged_hit", "burn", "While Unkillable, Ranged hits apply 1 Burn stack (max 12).", None, None),
    ],
    76: [
        ("melee_kill", "ammo_reload", "Melee Kills transfer 10% missing clip ammo from Reserve to clip.", 10, "%"),
    ],
    77: [
        ("always_on", "all_dr", "+20% Ranged Damage Reduction (ranged_damage_taken_multiplier = 0.8).", 20, "%"),
    ],
    78: [
        ("melee_hit", "damage_bonus", "Activating Melee Weapon Special grants +20% Melee Damage for 5s.", 20, "%"),
    ],
    79: [
        ("melee_kill", "toughness_replenish", "Killing an enemy targeting an Ally restores 7.5% Toughness to Ally & 5% to you.", 5, "%"),
        ("melee_kill", "team_utility", "Restores 7.5% Toughness to the targeted Ally.", 7.5, "%"),
    ],
    80: [
        ("target_burning", "damage_bonus", "+15% Damage vs Burning and Electrocuted enemies.", 15, "%"),
    ],
    81: [
        ("dodge", "ammo_reload", "-75% Spread & -50% Recoil for 3s on successful Dodge.", 75, "%"),
    ],
    82: [
        ("damage_taken", "yellow_toughness", "While Unkillable, gain +5 Yellow Toughness/s (max 8 stacks = +40 for 5s).", 40, "flat"),
    ],
}

# Concise 1–3 line engine summaries per non-stat node
CODEX: dict[int, str] = {
    1: "`zealot_bleeding_crits` + `zealot_bleeding_crits_effect`: `on_melee_hit` crits apply Bleed; melee hits on bleeding targets grant +10% Crit Chance × 3 stacks (3s).",
    2: "`zealot_backstab_damage`: Grants `allow_backstabbing` + `allow_flanking` keywords and flat +25% `backstab_damage` and `flanking_damage`.",
    3: "`zealot_resist_death`: Mandatory central keystone (`exclusiveGroup: None`). `on_damage_taken` lethal hit triggers 8s `keywords.unkillable` on a 120s cooldown.",
    4: "`zealot_preacher_melee_increase_next_melee_proc`: `on_sweep_finish` lerps `melee_damage` by +5% per target hit on the previous swing (max 5 stacks = +25%).",
    5: "`zealot_preacher_damage_vs_disgusting`: Passive +20% `disgustingly_resilient_damage` (Infested) and `resistant_damage` (Unyielding).",
    6: "`zealot_stacking_melee_damage`: `on_melee_hit` adds stacking +4% `melee_damage` for 5s (max 5 stacks = +20%).",
    7: "`zealot_flame_grenade_thrown`: 3 max charges; 1.7s fuse spawns a 15s fire hazard applying Burn and stagger.",
    8: "`zealot_passive_replenish_throwing_knives_from_melee_kills`: 12 max charges; `on_elite_or_special_melee_kill` refunds +1 knife; ammo pickups also refill knives (`ammo_gives_grenades`).",
    9: "`zealot_reduced_toughness_damage_taken_on_critical_strike_hits`: `on_crit` (melee or ranged) grants +40% TDR (`toughness_damage_taken_multiplier`) for 4s.",
    10: "`zealot_toughness_on_dodge`: `on_successful_dodge` replenishes 15% Toughness with a 0.5s internal cooldown.",
    12: "`zealot_toughness_while_shooting`: Patch 1.14.1 continuous `update_func` buff replenishing `10% * dt` Toughness while `shooting_status.shooting` is true (+0.5s linger).",
    13: "`zealot_recuperate_a_portion_of_damage_taken`: `on_damage_taken` with `damage_amount > 0` heals 20% of health damage taken over 4s (`allow_proc_while_active = true`).",
    14: "`zealot_preacher_segment_breaking_half_damage`: Grants `health_segment_breaking_reduce_damage_taken` (-40% damage on wound-crossing hits).",
    15: "`zealot_toughness_on_heavy_kills`: `on_kill` with `CheckProcFunctions.on_heavy_hit` replenishes 10% Toughness.",
    17: "`zealot_coherency_toughness_damage_resistance_improved`: Coherency Aura granting +15% TDR (`toughness_damage_taken_multiplier`) to team.",
    18: "`zealot_critstrike_damage_on_dodge`: `on_successful_dodge` grants +50% `finesse_modifier_bonus` for 3s.",
    19: "`zealot_preacher_coherency_corruption_healing_improved`: `interval_buff` (1s) cleansing 1.5 Corruption/s from the current Wound for team in Coherency.",
    20: "`zealot_channel_toughness_bonus` (`zealot_relic`, 60s CD): Channels 5 pulses (0.8s interval), staggering nearby enemies, restoring 50% self / 25% team Toughness, and stacking +15 flat Yellow Toughness × 5 (+75 for 10s).",
    21: "`zealot_preacher_ally_defensive`: `on_damage_taken` (`damage_amount > 0`) grants +60% Damage Reduction for 4s (8s cooldown).",
    22: "`zealot_combat_ability_dash` (30s CD): Targeted dash (7m–21m) restoring 50% Toughness, +20% Attack Speed (10s), and guaranteeing next melee hit Crits with +25% Damage and +100% Rending.",
    23: "`zealot_channel_toughness_damage_reduction`: `stepped_stat_buff` (`exclusiveGroup: prayer_1`), stacking +8% TDR per Chorus pulse (max 5 stacks = +40% for 10s).",
    24: "`zealot_channel_damage`: Stacking +6% `damage` per Chorus pulse (`exclusiveGroup: prayer_1`, max 5 stacks = +30% for 10s).",
    25: "`zealot_push_attacks_attack_speed`: Tracks `on_push_finish` -> follow-up attack to grant +10% `melee_attack_speed` for 5s.",
    26: "`zealot_additional_charge_of_ability`: Increases Fury of the Faithful `max_charges` to 2.",
    27: "`zealot_movement_enhanced`: Passive melee stun immunity + `on_damage_taken` grants +15% Movement Speed for 2s.",
    28: "`zealot_invisibility` (30s CD): 3s `keywords.invisible` + `allow_backstabbing` +20% Move Speed, +150% Backstab, +150% Finesse, +100% Crit Chance, +100% Melee Rending.",
    29: "`zealot_decrease_threat_increase_backstab_damage`: +2s Shroudfield duration (5s); leaving Stealth grants +50% `backstab_damage` and `threat_weight_multiplier = 0.25` (-75% threat) for 5s.",
    30: "`zealot_stamina_on_block_break`: `keywords.stun_immune_block_broken` + restores 50% Stamina on block break (12s CD).",
    31: "`zealot_damage_reduction_after_dodge`: `on_successful_dodge` grants `damage_taken_multiplier = 0.75` (+25% All-DR) for `active_duration = 2.5s`.",
    32: "`zealot_toughness_regen_in_melee`: Broadphase 5m check replenishing 2.5% + 1% per extra enemy Toughness/s (max 7.5%/s; Monstrosities count as 5).",
    33: "`zealot_leaving_stealth_restores_toughness`: Restores 50% Toughness on Shroudfield and grants +30% All-DR (`0.7` multiplier) for 8s on leaving Stealth.",
    34: "`zealot_increased_melee_attack_speed`: Passive +10% `melee_attack_speed` and +5% `movement_speed`.",
    35: "`zealot_cooldown_based_on_health` (`exclusiveGroup: cdr_1`): Server update loop granting up to +50% Ability CDR as Health drops toward 25%.",
    36: "`zealot_preacher_more_segments`: Flat +2 `extra_max_amount_of_wounds`.",
    37: "`zealot_martyrdom_base` (`exclusiveGroup: keystone`): `lerped_stat_buffs` granting +10% `melee_damage` per missing Wound up to 5 stacks (+50%).",
    38: "`zealot_martyrdom_toughness`: Lerped `toughness_damage_taken_modifier` granting +7.5% TDR per Martyrdom stack (max +37.5%).",
    39: "`zealot_martyrdom_attack_speed`: Lerped `melee_attack_speed` granting +6% per Martyrdom stack (max +30%).",
    40: "`zealot_close_ranged_damage`: Conditional `damage_near` (+25%) while ranged weapon is wielded.",
    41: "`zealot_combat_ability_weakspot_backstab_hit_cooldown` (`exclusiveGroup: cdr_1`): Melee Backstab or Weakspot hits grant +75% Ability CDR for 2s.",
    42: "`zealot_quickness_passive` (`exclusiveGroup: keystone`): Builds up to 20 Momentum while moving; `on_hit` consumes stacks for +1% Damage, +1% Melee & Ranged Attack Speed per stack (6s).",
    43: "`zealot_momentum_toughness_replenish`: Replenishes 0.5% Toughness per spent Momentum stack over active duration (up to 10%).",
    44: "`zealot_quickness_passive_dodge_stacks`: `on_successful_dodge` adds +3 Momentum child stacks.",
    45: "`zealot_combat_ability_crits_reduce_cooldown` (`exclusiveGroup: cdr_1`): Melee Critical Hits grant +100% Ability Cooldown Regen for 3.25s.",
    46: "`zealot_resist_death_leech` (`exclusiveGroup: resist_death_1`): While `keywords.unkillable`, `on_damage_dealt` leeches Health (3x for Melee) capped at 25% Max HP; staggers on proc.",
    47: "`zealot_fanatic_rage` (`exclusiveGroup: keystone`): 25 deaths within 25m (or Crits) trigger 8s Fury (+15% Crit Chance).",
    48: "`zealot_fanatic_rage_toughness_on_max`: Triggering Fury restores 50% Toughness; while active grants +25% TDR and 2% Toughness/s.",
    49: "`zealot_preacher_increased_crit_chance`: Increases Blazing Piety Fury bonus by +10% Crit Chance (+25% total).",
    50: "`zealot_preacher_spread_fanatic_rage`: Shares +10% Crit Chance to Allies in Coherency while Fury is active.",
    51: "`zealot_improved_stun_grenade`: 3 charges; `explosion_radius_modifier_shock = 0.5` (12m radius), 8s Electrocution & stagger ignoring Bulwark shields.",
    52: "`zealot_fotf_refund_cooldown`: Elite/Specialist kill within 5s of Fury of the Faithful refunds 20% Ability Cooldown (max once per use).",
    53: "`zealot_stamina_cost_multiplier_aura`: Coherency Aura granting `stamina_cost_multiplier = 0.85` (-15%) and `stamina_regeneration_delay = -0.15s`.",
    54: "`zealot_uninterruptible_no_slow_heavies`: Conditional `uninterruptible` + `stun_immune` + zero movement penalty while charging Heavy Melee.",
    55: "`zealot_stacking_melee_damage_after_dodge`: `on_successful_dodge` grants +5% Damage for 8s (max 3 stacks = +15%).",
    56: "`zealot_sprint_improvements`: Passive +10% `sprint_movement_speed` and -10% `sprinting_cost_multiplier`; sprinting 1s grants Slowdown Immunity.",
    57: "`zealot_damage_vs_nonthreat`: Passive +20% `damage_vs_nonthreat`.",
    58: "`zealot_preacher_push_on_hit`: `on_player_hit_received` knocks back melee attacker (8s cooldown).",
    59: "`zealot_martyrdom_toughness_modifier`: Lerped `toughness_replenish_modifier` (+5% per Martyrdom stack, max +25%).",
    60: "`zealot_quickness_increased_duration`: Extends Inexorable Judgement active duration from 6s to 10s.",
    61: "`zealot_bled_enemies_take_more_damage`: `on_bleeding_buff_added` applies `zealot_bled_enemies_take_more_damage_effect` (`damage_taken_multiplier = 1.15`, 5s) to target.",
    62: "`zealot_more_power_when_low_on_stamina`: Lerps `melee_damage` up to +20% as Stamina approaches 0%.",
    63: "`zealot_melee_crits_restore_stamina`: Melee Critical Hit restores 10% Stamina (1s cooldown).",
    64: "`zealot_revive_speed`: +25% `revive_speed_modifier`; `on_revive`/`on_rescue`/`on_pull_up`/`on_remove_net` grants ally +10% Move Speed and +15% TDR (5s).",
    65: "`zealot_damage_vs_elites`: Passive +15% `damage_vs_elites`.",
    66: "`zealot_weakspot_damage_reduction`: `on_weakspot_kill` grants +15% All-DR for 4s.",
    68: "`zealot_elite_kills_empowers`: `on_elite_kill` grants +10% Damage and 15% Toughness over 5s.",
    69: "`zealot_invisibility_refund_cooldown`: Stealth Kill refunds 50% (Monster), 30% (Ogryn), or 15% (other) Shroudfield cooldown.",
    70: "`zealot_suppress_on_backstab_kill`: Heavy Melee Backstab Kill triggers 8m high-value suppression burst (5s cooldown).",
    71: "`zealot_corruption_resistance_stacking`: Lerped `corruption_taken_multiplier` granting +10% Corruption Resistance per Martyrdom stack (max +50%).",
    72: "`zealot_backstab_periodic_damage`: Grants `allow_backstabbing` and +50% `backstab_damage` on an 8s cooldown.",
    73: "`zealot_offensive_vs_many`: Lerps up to +10% `damage` and +50% `max_hit_mass_attack_modifier` (Cleave) for every 2 enemies within 5m (max 5 stacks).",
    74: "`zealot_resist_death_ability` + `zealot_resist_death_offensive` (`exclusiveGroup: resist_death_1`): `on_combat_ability` applies 4s `zealot_resist_death_temp` (`unkillable`); while `unkillable`, grants +10% `damage` and +10% `attack_speed`.",
    75: "`zealot_resist_death_fire`: While `keywords.unkillable`, `on_hit` applies `flamer_assault` Burn (3 stacks Melee / 1 stack Ranged, capped at 12 stacks).",
    76: "`zealot_reload_from_melee`: `on_melee_kill` accumulates 10% of missing secondary clip ammo and transfers whole rounds from reserve to clip.",
    77: "`zealot_reduced_damage_from_ranged`: Passive `ranged_damage_taken_multiplier = 0.8` (+20% Ranged DR).",
    78: "`zealot_weapon_special_damage`: `on_weapon_special_activate` (primary slot) grants `zealot_weapon_special_damage_effect` (+20% Melee Damage for 5s).",
    79: "`zealot_melee_kills_restore_toughness_to_target`: `on_melee_kill` checks `params.attacked_unit_target_unit` — if an ally, restores 7.5% Toughness to them and 5% to you.",
    80: "`zealot_dmg_vs_burning_electrocuted`: Passive +15% `damage_vs_burning` and `damage_vs_electrocuted`.",
    81: "`zealot_improved_weapon_handling_after_dodge`: `on_successful_dodge` grants -75% `spread_modifier` and -50% recoil for 3s.",
    82: "`zealot_resist_death_golden_toughness`: While `keywords.unkillable`, ticks every 1s to stack `zealot_resist_death_golden_toughness_buff` (+5 Yellow Toughness × 8 max = +40 for 5s).",
}

# Initial Lua-verified alerts (expanded further in Phase 3B Carbon High audit)
ALERTS: dict[int, list[dict[str, str]]] = {
    47: [
        {
            "level": "note",
            "text": "Counts Every Nearby Death — `zealot_fanatic_rage` procs on `on_minion_death` (any killer, any damage type within 25m) plus `on_hit` crits; your own melee kills are not required. Its `conditional_stat_buffs` 25% TDR only activates with the Stalwart modifier (`template_data.toughness_on_max`).",
        },
    ],
    27: [
        {
            "level": "hidden",
            "text": "Permanent Slow + Stun Immunity — `zealot_movement_enhanced` lists `keywords.slowdown_immune` and `keywords.stun_immune` on the base `proc_buff` (not `proc_keywords`), so both are active at all times while talented; only the +15% Movement Speed (`proc_stat_buffs`, 2s) requires taking damage. Tooltip only mentions melee stuns.",
        },
    ],
    3: [
        {
            "level": 'note',
            "text": "Central Mandatory Keystone (Does Not Lock Bottom Keystones) — Until Death has `type: 'keystone'` with `exclusiveGroup: None`, so it does NOT conflict with Blazing Piety, Martyrdom, or Inexorable Judgement. Its subnodes Holy Revenant (46) and Zealous Pilgrim (74) share `exclusiveGroup: 'resist_death_1'`.",
        },
    ],
    12: [
        {
            "level": 'note',
            "text": "Patch 1.14.1 Rework: Continuous Toughness While Shooting — `zealot_toughness_while_shooting` was reworked from '10% Toughness on Ranged Kill' to a continuous `update_func` replenishing 10% Toughness/s while firing your secondary weapon (including 0.5s after stopping).",
        },
    ],
    31: [
        {
            "level": 'note',
            "text": 'True All-Damage Reduction (2.5s Duration) — `zealot_damage_reduction_after_dodge` sets `damage_taken_multiplier = 0.75` (+25% All-DR, reducing both Toughness and Health damage multiplicatively) for `active_duration = 2.5s`.',
        },
    ],
    61: [
        {
            "level": 'note',
            "text": 'Applies +15% Damage Taken Debuff (Not +115%) — `zealot_bled_enemies_take_more_damage` sets `damage_taken_multiplier = 1.15` (+15% team-wide damage taken for 5s on targets you bleed).',
        },
    ],
    76: [
        {
            "level": 'hidden',
            "text": 'Procs on ANY Melee Kill (Not Only Backstabs) — `zealot_reload_from_melee` uses `check_proc_func = CheckProcFunctions.on_melee_kill` with no backstab check, transferring 10% of missing clip ammo from reserve on every melee kill.',
        },
    ],
}

PRESETS: list[dict] = [
    {
        "id": "fury-blazing-piety",
        "name": "Crit Fanatic (Blazing Piety)",
        "tagline": (
            "30/30 High-Crit Blender · Fury of the Faithful + Redoubled Zeal · Benediction Aura · "
            "Scourge + Enduring Faith + Full Blazing Piety Loop"
        ),
        "keystone": "Blazing Piety",
        "pickedIds": [
            4, 10, 15, 18, 5, 65, 8, 3, 46,
            6, 68, 54, 17, 21, 64, 73, 34, 22, 26, 52,
            11, 1, 61, 45, 9, 63, 47, 48, 49, 50,
        ],
    },
    {
        "id": "chorus-martyrdom",
        "name": "Havoc Anchor (Martyrdom + Chorus)",
        "tagline": (
            "30/30 Frontline Tank · Chorus of Spiritual Fortitude + Holy Cause (+40% Team TDR) · "
            "Beacon of Purity · 5-Stack Martyrdom (+50% Damage / +37.5% TDR / +30% Attack Speed)"
        ),
        "keystone": "Martyrdom",
        "pickedIds": [
            4, 32, 10, 18, 77, 5, 65, 7, 3, 46, 82,
            21, 58, 64, 73, 19, 34, 20, 23,
            16, 13, 62, 35, 36, 14, 37, 38, 71, 39, 59,
        ],
    },
    {
        "id": "shroudfield-judgement",
        "name": "Stealth Assassin (Inexorable Judgement)",
        "tagline": (
            "30/30 High-Mobility Duelist · Shroudfield + Master-Crafted + Perfectionist · "
            "Zealous Pilgrim (4s Unkillable on Stealth) · Full 20-Stack Inexorable Judgement"
        ),
        "keystone": "Inexorable Judgement",
        "pickedIds": [
            2, 10, 15, 18, 5, 65, 8, 3, 74,
            27, 57, 76, 31, 66, 53, 34, 28, 29, 33, 69,
            67, 72, 70, 41, 55, 56, 42, 43, 44, 60,
        ],
    },
]
