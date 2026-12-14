"""
Sanctuary Vault — Arbites (`adamant`) Mechanics Spec.

Compiles with `scripts/raw_db/adamant_digest.json` via:
    python scripts/compile_class_vault.py adamant
"""
from __future__ import annotations

from typing import Any

META: dict[str, Any] = {
    "displayName": "Arbites",
    "patch": "1.14.1",
    "layoutMode": "columns",
    "baseStats": {
        "health": 200,
        "toughness": 80,
        "stamina": 3,
        "critChance": 7.5,
        "wounds": 3,
    },
    "branchLabels": [
        {"label": "EXECUTION ORDER", "x": 680, "y": 2680},
        {"label": "TERMINUS WARRANT", "x": 1040, "y": 2680},
        {"label": "FORCEFUL", "x": 1400, "y": 2680},
    ],
}

EXTRA_KEYWORDS: dict[str, tuple[str, str, str, str, str]] = {
    "companion_action": (
        "active_trigger",
        "Cyber-Mastiff Action",
        "Cobalt Brass",
        "#3B9EE8",
        "Your Cyber-Mastiff attacking, pouncing, pinning an enemy, or staying within proximity.",
    ),
    "companion_buff": (
        "active_effect",
        "Cyber-Mastiff Power",
        "Neon Cyber-Blue",
        "#2ED8FF",
        "Boosts Cyber-Mastiff damage, target priority, augments, or companion coherency.",
    ),
}

EXTRA_EFFECT_FEEDS_TRIGGER: dict[str, list[str]] = {
    "companion_buff": ["companion_action", "elite_special_kill", "stagger_push"],
    "electrocution": ["companion_action"],
    "bleed": ["companion_action"],
    "brittleness": ["companion_action"],
}

NAME_OVERRIDES: dict[int, str] = {
    28: "Melee Damage Boost Medium",
    30: "Will of the Lex",
    31: "Adamant Will",
    32: "Targets Acquired",
    33: "Arbites Vigilant",
    34: "Judicial Force",
    40: "Blessed Armament",
    41: "Writ of Execution",
    42: "Bloodlust",
    43: "Inspiring Recitation",
    44: "Fear of Justice",
    45: "Commendation from Condemnation",
    46: "Targeted Brutality",
    47: "Engage",
    58: "Kill Order",
    60: "Obstinate",
    61: "Terminal Decree",
    62: "Efficient Killer",
    63: "Malocator",
    64: "No Lenience",
    65: "Keeping Protocol",
    66: "Not Far Behind",
    78: "Writ of Judgement",
}

DESC_OVERRIDES: dict[int, str] = {
    7: (
        "Throw an Arbites Grenade that explodes after a short delay.\n"
        "• 4 Max Grenades.\n"
        "• This is an augmented version of Arbites Grenade."
    ),
    9: (
        "Charge forward and Bash, causing high Stagger to enemies in front of you, and gain for 6 seconds:\n"
        "• +25% Damage,\n"
        "• +50% Impact.\n\n"
        "• During the Bash you count as Blocking.\n"
        "• Base Cooldown: 20 seconds."
    ),
    10: (
        "Deploy a Nuncio-Aquila in a target direction that buffs Allies and debuffs Enemies within 7.5 meters.\n\n"
        "Allies:\n"
        "• 7.5% Toughness per second,\n"
        "• +30% Suppression Dealt,\n"
        "• +30% Impact,\n"
        "• -25% Recoil,\n"
        "• Stun, Slowdown, and Suppression Immunity.\n\n"
        "Enemies:\n"
        "• +15% Damage Taken.\n\n"
        "• Lasts 20 seconds. Base Cooldown: 60 seconds."
    ),
    11: (
        "Enter Castigator's Stance for 10 seconds, during which you have:\n"
        "• +20% Strength,\n"
        "• +15% Movement Speed,\n"
        "• -70% Damage Taken,\n"
        "• -100% Movement Speed Penalty from Actions.\n"
        "• On activation you replenish all Toughness.\n"
        "• You cannot Sprint.\n\n"
        "• Base Cooldown: 50 seconds."
    ),
    12: (
        "Throw a Voltaic Shock Mine that activates as it lands.\n"
        "For 15 seconds it will Electrocute all enemies within 3 meters.\n"
        "• 2 Max Charges."
    ),
    22: "• +10% Toughness Damage Reduction.",
    27: "• +10% Ranged Damage.",
    28: "• +10% Melee Damage.",
    29: (
        "You are no longer accompanied by your Cyber-Mastiff, but gain:\n"
        "• +20% Damage,\n"
        "• +10% Attack Speed,\n"
        "• +15% Toughness Damage Reduction.\n\n"
        "Blitz Ability:\n"
        "• +1 max charge.\n"
        "• 1 charge replenished every:\n"
        "  • 45 seconds — Arbites Grenade,\n"
        "  • 90 seconds — Voltaic Shock Mine."
    ),
    38: "• +25% Cleave.",
    39: "• +25% Impact.",
    40: (
        "During Castigator's Stance, Ranged Kills replenish:\n"
        "• Up to 10% of the total Ammo in your Clip from Reserve.\n"
        "• Rounded Up. Can occur once per Attack."
    ),
    41: (
        "During Castigator's Stance, each Elite or Specialist Kill grants:\n"
        "• +7.5% Damage.\n"
        "• Maximum 6 Stacks. Lasts 12 seconds."
    ),
    42: "During Castigator's Stance your Cyber-Mastiff has:\n• +75% Damage.",
    44: (
        "Affected enemies also gain debuffs to their Melee Attacks:\n"
        "• -25% Damage,\n"
        "• +25% time between attacks."
    ),
    46: (
        "At charge end, reduce Cooldown of Break the Line per hit during charge:\n"
        "• 1 second per Elite/Specialist/Monstrosity,\n"
        "• 0.5 seconds per other enemy.\n"
        "• Max reduction: 5 seconds."
    ),
    47: "• +7.5 meters to the distance of Break the Line.",
    65: (
        "Killing a Marked Enemy grants:\n"
        "• +1% Damage vs Monstrosities and\n"
        "• +1% Damage Resistance vs Monstrosities.\n"
        "• Stacks 30 times.\n"
        "• Lasts until the end of the Mission."
    ),
    85: "Enemies Staggered by your Melee Attacks or Pushes take +15% Melee Damage for 5 seconds.",
}

# Trigger -> Effect pairs for every non-root node (1..86)
PAIRS: dict[int, list[tuple[str, str, str, float | int | None, str | None]]] = {
    # --- Auras ---
    1: [
        ("coherency", "tdr", "+7.5% Toughness Damage Reduction for you and Allies in Coherency", 7.5, "%"),
        ("companion_action", "team_utility", "Your Cyber-Mastiff counts towards unit Coherency", None, None),
    ],
    2: [
        ("coherency", "ammo_reload", "+12.5% Reload Speed for you and Allies in Coherency", 12.5, "%"),
    ],
    8: [
        ("coherency", "damage_bonus", "+10% Damage vs Staggered for you and Allies in Coherency", 10, "%"),
    ],
    # --- Keystones (keystone_1 & dog_1 & Lone Wolf) ---
    3: [
        ("tag_ping", "toughness_replenish", "Killing a Marked Elite/Special/Boss replenishes 15% Toughness", 15, "%"),
        ("tag_ping", "damage_bonus", "+10% Damage for 8s after killing a Marked Enemy", 10, "%"),
        ("tag_ping", "attack_speed", "+10% Attack Speed for 8s after killing a Marked Enemy", 10, "%"),
        ("companion_action", "companion_buff", "Cyber-Mastiff gains +150% Damage for 8s after attacking a Marked Enemy", 150, "%"),
    ],
    4: [
        ("ranged_hit", "strength", "Wielding Melee spends Melee Justice stacks for +10% Melee Strength (12s)", 10, "%"),
        ("reload_swap", "tdr", "Wielding Melee spends Melee Justice stacks for +20% TDR (12s)", 20, "%"),
        ("melee_hit", "strength", "Wielding Ranged spends Ranged Justice stacks for +10% Ranged Strength (12s)", 10, "%"),
        ("reload_swap", "cleave_impact", "Wielding Ranged spends Ranged Justice stacks for +50% Ranged Cleave (12s)", 50, "%"),
        ("reload_swap", "stagger_suppress", "Wielding Ranged spends Ranged Justice stacks for +50% Suppression (12s)", 50, "%"),
    ],
    5: [
        ("stagger_push", "cleave_impact", "+5% Impact per Forceful stack (up to +50% at 10 stacks, 5s)", 50, "%"),
        ("block", "all_dr", "+2.5% All-Damage Resistance per Forceful stack (up to ~22.4% at 10 stacks)", 22.4, "%"),
        ("damage_taken", "all_dr", "Removes 1 Forceful stack on unblocked Damage taken (0.25s ICD; refreshes duration)", None, None),
    ],
    29: [
        ("always_on", "damage_bonus", "Disables Cyber-Mastiff: +20% Damage", 20, "%"),
        ("always_on", "attack_speed", "Disables Cyber-Mastiff: +10% Attack Speed", 10, "%"),
        ("always_on", "tdr", "Disables Cyber-Mastiff: +15% Toughness Damage Reduction", 15, "%"),
        ("always_on", "cooldown_reduction", "+1 max Blitz charge; replenishes 1 charge every 45s (Grenade) or 90s (Shock Mine)", 1, "flat"),
    ],
    69: [
        ("companion_action", "companion_buff", "+50% Cyber-Mastiff Damage vs Ranged Enemies; prioritizes Ranged targets", 50, "%"),
    ],
    70: [
        ("companion_action", "companion_buff", "+25% Cyber-Mastiff Damage vs Elites & Specialists; prioritizes Elite/Special targets", 25, "%"),
    ],
    # --- Blitz (blitz_1) ---
    6: [
        ("blitz_grenade", "electrocution", "Detonates at Cyber-Mastiff (4m, 2 charges, 50s CD), Electrocuting nearby enemies", None, None),
        ("companion_action", "stagger_suppress", "Forces 2.5s light Stagger in 4m radius around Cyber-Mastiff", None, None),
    ],
    7: [
        ("blitz_grenade", "damage_bonus", "Augmented Arbites Grenade explosion (4 Max Grenades)", 4, "flat"),
        ("blitz_grenade", "stagger_suppress", "High-impact explosive stagger on detonation", None, None),
    ],
    12: [
        ("blitz_grenade", "electrocution", "Voltaic Shock Mine Electrocuting all enemies within 3m for 15s (2 charges)", None, None),
    ],
    # --- Combat Abilities (ability_1) ---
    9: [
        ("combat_ability", "stagger_suppress", "Charge forward and Bash, causing high Stagger in front (20s CD)", None, None),
        ("combat_ability", "damage_bonus", "+25% Damage for 6s after Break the Line", 25, "%"),
        ("combat_ability", "cleave_impact", "+50% Impact for 6s after Break the Line", 50, "%"),
        ("combat_ability", "block_stamina", "Counts as Blocking (melee & ranged) during the Bash", None, None),
    ],
    10: [
        ("combat_ability", "toughness_replenish", "Nuncio-Aquila (7.5m, 20s, 60s CD): 7.5% Toughness/s for Allies", 7.5, "%/s"),
        ("combat_ability", "team_utility", "Allies gain +30% Impact, +30% Suppression, -25% Recoil", 30, "%"),
        ("combat_ability", "immunities", "Allies in Nuncio-Aquila gain Stun, Slowdown, and Suppression Immunity", None, None),
        ("combat_ability", "damage_bonus", "Enemies inside Nuncio-Aquila take +15% Damage", 15, "%"),
    ],
    11: [
        ("combat_ability", "strength", "Castigator's Stance (10s, 50s CD): +20% Strength", 20, "%"),
        ("combat_ability", "all_dr", "-70% All-Damage Taken during Castigator's Stance (+2s linger = 12s total)", 70, "%"),
        ("combat_ability", "toughness_replenish", "Replenishes 100% Toughness on activation", 100, "%"),
        ("combat_ability", "mobility_utility", "+15% Movement Speed and -100% Action Move Penalty (cannot Sprint)", 15, "%"),
    ],
    # --- Stat Nodes ---
    22: [("always_on", "tdr", "+10% Toughness Damage Reduction", 10, "%")],
    27: [("always_on", "damage_bonus", "+10% Ranged Damage", 10, "%")],
    28: [("always_on", "damage_bonus", "+10% Melee Damage", 10, "%")],
    38: [("always_on", "cleave_impact", "+25% Cleave", 25, "%")],
    39: [("always_on", "cleave_impact", "+25% Impact", 25, "%")],
    # --- Upper & Mid Default Nodes ---
    13: [
        ("companion_action", "toughness_replenish", "5% Toughness replenished per second while Cyber-Mastiff is within 8m", 5, "%/s"),
    ],
    14: [
        ("reload_swap", "damage_bonus", "+15% Ranged Damage for 5s after Reloading", 15, "%"),
    ],
    15: [
        ("melee_hit", "attack_speed", "+10% Melee Attack Speed for 3s on hitting 3+ enemies with a Melee Attack", 10, "%"),
    ],
    16: [
        ("elite_special_kill", "toughness_replenish", "10% Toughness instantly + 10% over 4s on Elite/Specialist Kill", 20, "%"),
    ],
    17: [
        ("melee_kill", "toughness_replenish", "5% Toughness on killing an enemy within 12.5m", 5, "%"),
        ("ranged_kill", "toughness_replenish", "5% Toughness on killing an enemy within 12.5m", 5, "%"),
    ],
    18: [
        ("stagger_push", "toughness_replenish", "7.5% Toughness replenished on Staggering Melee Attack", 7.5, "%"),
    ],
    19: [
        ("companion_action", "electrocution", "Cyber-Mastiff Electrocutes enemies it attacks for 5s", None, None),
    ],
    20: [
        ("spend_stamina", "toughness_replenish", "10% Toughness replenished over 3s per 1 Stamina spent", 10, "%"),
    ],
    21: [
        ("damage_taken", "all_dr", "Caps maximum Health damage taken from any single attack at 50", 50, "flat"),
    ],
    23: [
        ("always_on", "max_stats", "+25 Max Toughness", 25, "flat"),
    ],
    24: [
        ("always_on", "ammo_reload", "+25% Ammo Capacity", 25, "%"),
    ],
    25: [
        ("always_on", "corruption_defense", "+20% Corruption Resistance and +75% Reduced Damage from Toxic Gas", 20, "%"),
    ],
    26: [
        ("melee_hit", "tdr", "+20% Toughness Damage Reduction for 5s on hitting 3+ enemies with an Attack", 20, "%"),
        ("ranged_hit", "tdr", "+20% Toughness Damage Reduction for 5s on hitting 3+ enemies with an Attack", 20, "%"),
    ],
    35: [
        ("companion_action", "bleed", "Applies 6 stacks of Bleed to enemies knocked away by Cyber-Mastiff's Pounce", 6, "stacks"),
    ],
    36: [
        ("elite_special_kill", "all_dr", "+25% All-Damage Resistance for 5s after Elite or Specialist Kill", 25, "%"),
    ],
    37: [
        ("stagger_push", "all_dr", "+3% All-DR per stack until next Melee hit (1/stagger, 5 vs Ogryn/Monster, max 5 = ~14.1%, 8s)", 14.1, "%"),
    ],
    48: [
        ("always_on", "max_stats", "+25 Max Toughness", 25, "flat"),
    ],
    49: [
        ("companion_action", "brittleness", "Cyber-Mastiff applies 6 stacks of Brittleness on attack", 6, "stacks"),
    ],
    50: [
        ("dodge", "damage_bonus", "+15% Damage for 5s after Successful Dodge", 15, "%"),
    ],
    51: [
        ("weakspot", "strength", "+2% Weakspot Strength per stack (max 8 = +16%, 10s)", 16, "%"),
    ],
    52: [
        ("elite_special_kill", "ammo_reload", "+20% Reload Speed on next reload after Elite or Specialist Kill", 20, "%"),
    ],
    53: [
        ("ranged_hit", "mobility_utility", "+15% Movement Speed for 3s on Ranged Hit", 15, "%"),
    ],
    54: [
        ("elite_special_kill", "damage_bonus", "+10% Damage for 4s on Elite or Specialist Kill", 10, "%"),
        ("elite_special_kill", "mobility_utility", "+10% Movement Speed for 4s on Elite or Specialist Kill", 10, "%"),
    ],
    55: [
        ("stagger_push", "cleave_impact", "+75% Cleave for 5s after Pushing", 75, "%"),
    ],
    56: [
        ("block", "toughness_replenish", "15% Toughness over 3s on Block + 10% instant Toughness on Perfect Block (1s CD)", 25, "%"),
    ],
    57: [
        ("heavy_attack", "damage_bonus", "+15% Damage for 5s after Heavy Melee Attack", 15, "%"),
    ],
    59: [
        ("stagger_push", "rending", "+15% Melee Rending against Staggered Enemies", 15, "%"),
    ],
    67: [
        ("melee_kill", "crit_chance", "+2% Critical Strike Chance on Kill (max 8 stacks = +16%, 10s)", 16, "%"),
        ("ranged_kill", "crit_chance", "+2% Critical Strike Chance on Kill (max 8 stacks = +16%, 10s)", 16, "%"),
    ],
    68: [
        ("crit", "rending", "+20% Rending on Ranged Critical Strike", 20, "%"),
    ],
    71: [
        ("always_on", "block_stamina", "+1 Effective Dodge and +25% Dodge Duration (0.2s -> 0.25s)", 1, "flat"),
    ],
    72: [
        ("always_on", "damage_bonus", "+20% Damage to Ogryns and Monstrosities", 20, "%"),
    ],
    73: [
        ("melee_hit", "damage_bonus", "+15% Melee Damage on the first target hit by a Melee attack", 15, "%"),
        ("melee_hit", "cleave_impact", "+30% Impact on the first target hit by a Melee attack", 30, "%"),
    ],
    74: [
        ("companion_action", "damage_bonus", "+15% Damage vs Elites & Specialists for 8s on killing a Pounced Elite/Specialist", 15, "%"),
    ],
    75: [
        ("always_on", "damage_bonus", "+15% Damage to Enemies above 75% Health", 15, "%"),
    ],
    76: [
        ("companion_action", "tdr", "Killing Pounced Targets grants +20% TDR to you and Allies in Coherency (5s)", 20, "%"),
        ("companion_action", "toughness_replenish", "Killing Pounced Targets grants 2% Toughness/s (10% total) to Coherency Allies (5s)", 10, "%"),
    ],
    77: [
        ("sprint", "mobility_utility", "+5% Sprint Speed for 5s after Sliding", 5, "%"),
        ("melee_kill", "block_stamina", "+5% Stamina on Kill (0.75s CD)", 5, "%"),
        ("ranged_kill", "block_stamina", "+5% Stamina on Kill (0.75s CD)", 5, "%"),
    ],
    79: [
        ("stagger_push", "damage_bonus", "+15% Ranged Damage for 5s on Melee Staggering Hits", 15, "%"),
    ],
    80: [
        ("always_on", "ammo_reload", "+15% Clip Size (rounded up)", 15, "%"),
    ],
    81: [
        ("always_on", "damage_bonus", "+25% Damage vs Suppressed Enemies", 25, "%"),
    ],
    82: [
        ("melee_hit", "damage_bonus", "+2% Damage on Successful Attack (max 5 stacks = +10%, 5s)", 10, "%"),
        ("ranged_hit", "damage_bonus", "+2% Damage on Successful Attack (max 5 stacks = +10%, 5s)", 10, "%"),
    ],
    83: [
        ("stagger_push", "all_dr", "Enemies Staggered by Melee, Pushes, or Break the Line deal -20% Damage for 5s", 20, "%"),
    ],
    84: [
        ("weakspot", "stagger_suppress", "Melee Weakspot Hits make the Enemy count as Staggered for 4s", None, None),
    ],
    85: [
        ("stagger_push", "damage_bonus", "Enemies Staggered by Melee Attacks or Pushes take +15% Melee Damage for 5s", 15, "%"),
    ],
    86: [
        ("always_on", "block_stamina", "-15% Block Cost", 15, "%"),
        ("block", "damage_bonus", "+15% Damage for 8s on Perfect Block", 15, "%"),
        ("block", "attack_speed", "+15% Attack Speed for 8s on Perfect Block", 15, "%"),
    ],
    # --- Ability Modifiers ---
    40: [
        ("ranged_kill", "ammo_reload", "During Castigator's Stance: Ranged Kills transfer 10% Clip Ammo from Reserve (once per attack)", 10, "%"),
    ],
    41: [
        ("elite_special_kill", "damage_bonus", "During Castigator's Stance: +7.5% Damage per Elite/Special Kill (max 6 = +45%, 12s)", 45, "%"),
    ],
    42: [
        ("combat_ability", "companion_buff", "During Castigator's Stance: Cyber-Mastiff gains +75% Damage", 75, "%"),
    ],
    43: [
        ("combat_ability", "tdr", "Nuncio-Aquila Allies also gain +30% Toughness Damage Reduction", 30, "%"),
        ("combat_ability", "attack_speed", "Nuncio-Aquila Allies also gain +10% Attack Speed", 10, "%"),
        ("combat_ability", "team_utility", "Nuncio-Aquila Allies also gain +30% Revive Speed", 30, "%"),
    ],
    44: [
        ("combat_ability", "all_dr", "Nuncio-Aquila Enemies deal -25% Melee Damage and +25% time between attacks", 25, "%"),
    ],
    45: [
        ("combat_ability", "toughness_replenish", "Break the Line: +20% Toughness per Elite/Special/Monster hit (up to 100%)", 100, "%"),
        ("combat_ability", "block_stamina", "Break the Line: +15% Stamina per Elite/Special/Monster hit (up to 75%)", 75, "%"),
    ],
    46: [
        ("combat_ability", "cooldown_reduction", "Break the Line: -1s CD per Elite/Special/Monster, -0.5s per other hit (max 5s)", 5, "s"),
    ],
    47: [
        ("combat_ability", "mobility_utility", "+3.75m Break the Line charge distance (3.75m -> 7.5m total)", 3.75, "flat"),
    ],
    58: [
        ("combat_ability", "companion_buff", "After Combat Ability use: Cyber-Mastiff gains +50% Damage for 12s", 50, "%"),
    ],
    # --- Keystone Modifiers ---
    30: [
        ("stagger_push", "toughness_replenish", "+0.5% Toughness/s per Forceful stack (up to 5%/s at 10 stacks)", 5, "%/s"),
    ],
    31: [
        ("stagger_push", "immunities", "At 10 Forceful stacks (+3s linger): Stun Immunity", None, None),
        ("block", "block_stamina", "At 10 Forceful stacks (+3s linger): Perfect Blocks can block All Attacks", None, None),
    ],
    32: [
        ("stagger_push", "attack_speed", "At 10 Forceful stacks (+3s linger): +10% Attack Speed", 10, "%"),
        ("stagger_push", "cleave_impact", "At 10 Forceful stacks (+3s linger): +50% Cleave", 50, "%"),
    ],
    33: [
        ("combat_ability", "strength", "Combat Ability spends all Forceful stacks for +2.5% Strength/stack (up to +25%, 12s)", 25, "%"),
    ],
    34: [
        ("stagger_push", "stagger_suppress", "Stagger nearby enemies on reaching 0 or 10 Forceful stacks (5s separate CDs)", None, None),
    ],
    60: [
        ("reload_swap", "cooldown_reduction", "Spending 20 Terminus Warrant stacks grants +33% Ability Cooldown Regen for 12s", 33, "%"),
    ],
    61: [
        ("reload_swap", "toughness_replenish", "You and Allies in Coherency replenish +1% Toughness per Terminus Warrant stack spent (up to 20%)", 20, "%"),
    ],
    78: [
        ("reload_swap", "attack_speed", "Spending 20 Terminus Warrant stacks grants +10% Attack Speed for 12s", 10, "%"),
        ("reload_swap", "crit_chance", "Spending 20 Terminus Warrant stacks grants +10% Crit Chance for 12s", 10, "%"),
    ],
    62: [
        ("tag_ping", "crit_chance", "Killing a Marked Enemy grants +10% Crit Chance and +25% Crit Damage for 8s", 10, "%"),
    ],
    63: [
        ("tag_ping", "cooldown_reduction", "+50% Ability Cooldown Regeneration for 8s after killing a Marked Enemy", 50, "%"),
    ],
    64: [
        ("tag_ping", "rending", "+10% Rending for 8s after killing a Marked Enemy", 10, "%"),
    ],
    65: [
        ("tag_ping", "damage_bonus", "+1% Damage vs Monstrosities per Marked kill (max 30 stacks = +30%, mission-long)", 30, "%"),
        ("tag_ping", "all_dr", "+1% DR vs Monstrosities per Marked kill (max 30 stacks = ~26.0%, mission-long)", 26.0, "%"),
    ],
    66: [
        ("companion_action", "damage_bonus", "+10% Damage for 5s after Cyber-Mastiff Pounce", 10, "%"),
        ("companion_action", "mobility_utility", "+10% Movement Speed for 5s after Cyber-Mastiff Pounce", 10, "%"),
    ],
}

CODEX: dict[int, str] = {
    1: "`adamant_companion_aura` + `adamant_companion_counts_for_coherency`: Coherency aura granting `+7.5%` TDR (`toughness_damage_taken_modifier`) and registering your Cyber-Mastiff in `coherency_system`. Incompatible with `Lone Wolf`.",
    2: "`adamant_reload_speed_aura`: Coherency aura granting `+12.5%` `reload_speed` to you and allies in Coherency.",
    3: "`adamant_execution_order`: Server proc buff scanning `40m` (`120°` frontal cone + LoS; instant on Monsters/Captains, `3s` CD on Elites/Specials). Personal/companion kills on a marked target restore `15%` Toughness and grant `+10%` Damage, `+10%` Attack Speed, and `+150%` Cyber-Mastiff Damage (`8s`); `initial_pounce` on a marked target also grants the `+150%` dog buff.",
    4: "`adamant_terminus_warrant`: Ranged hits grant Melee Justice (`1`/enemy, `3`/weakspot, deduplicated per shot, cap `20`); melee hits grant Ranged Justice (`1`/hit, cap `20`, companion excluded). Swapping spends `>= 1` stack for `12s` base buffs (cancelled early if you swap back), while `20`-stack subnodes (`60`, `78`) persist the full `12s`.",
    5: "`adamant_forceful` -> `adamant_forceful_stacks`: Staggering hits (`target_number == 1`, companion excluded) and blocks grant Forceful (`max_stacks = 10`, `5s`). Each stack gives `+5%` `impact_modifier` and `damage_taken_multiplier = 0.975`. Unblocked hits remove 1 stack (`0.25s` ICD) and refresh remaining duration.",
    6: "`adamant_whistle` / `adamant_whistle_replenishment`: 2-charge, `50s` regen Blitz detonating at your Cyber-Mastiff (`4m` radius, `[600-200]` base damage, `2.5s` stagger + Electrocution). Disables grenade pickups (`no_grenades`) and is incompatible with `Lone Wolf`.",
    7: "`adamant_grenade_improved`: Augmented Arbites Grenade Blitz with `4` max charges (`extra_max_amount_of_grenades`).",
    8: "`adamant_damage_vs_staggered_aura`: Coherency aura granting `+10%` `damage_vs_staggered` to you and allies.",
    9: "`adamant_charge` / `adamant_charge_passive_buff`: `20s` cooldown dash-bash granting `count_as_blocking`, `count_as_blocking_vs_ranged`, and hound/netgunner dodge during lunge; applies `adamant_post_charge_buff` (`+25%` Damage, `+50%` Impact, `6s`) on lunge end.",
    10: "`adamant_area_buff_drone_improved` (`60s` CD, `20s` duration, `7.5m` radius): Deploys Nuncio-Aquila granting allies `7.5%` Toughness/s, `+30%` Impact, `+30%` Suppression, `-25%` Recoil, and Stun/Slow/Suppression immunity while debuffing enemies to take `+15%` Damage.",
    11: "`adamant_stance` -> `adamant_hunt_stance` (`50s` CD, `10s` duration): Instant `100%` Toughness refill plus `+20%` Strength (`power_level_modifier`), `+15%` Move Speed, `damage_taken_multiplier = 0.3` (`70%` All-DR, plus `2s` `adamant_hunt_stance_linger_dr` on exit), and `-100%` Action Move Penalty (`no_sprint`).",
    12: "`adamant_shock_mine` (`2` max charges): Deployable mine Electrocuting all enemies within `3m` for `15s`.",
    13: "`adamant_toughness_regen_near_companion`: Server update ticks `5%` Toughness/s (`Toughness.replenish_percentage`) while your Cyber-Mastiff is alive and within `8m` (checked every `0.1s`). Incompatible with `Lone Wolf`.",
    14: "`adamant_damage_after_reloading`: `on_reload` proc granting `+15%` `ranged_damage` for `5s` (`allow_proc_while_active = true`).",
    15: "`adamant_multiple_hits_attack_speed`: Melee attack hitting `>= 3` enemies grants `+10%` `melee_attack_speed` for `3s`.",
    16: "`adamant_elite_special_kills_replenish_toughness`: On Elite or Specialist kill, restores `10%` Toughness instantly plus `10%` over `4s`.",
    17: "`adamant_close_kills_restore_toughness`: Restores `5%` Toughness on killing any enemy within `12.5m`.",
    18: "`adamant_staggers_replenish_toughness`: `on_hit` (`on_staggering_hit` + `on_melee_hit`, `target_number == 1` only) restores `7.5%` Toughness.",
    19: "`adamant_dog_attacks_electrocute`: Cyber-Mastiff `companion_pounce` attacks apply `5s` Electrocution (`dog_attacks_electrocute_electrocute_buff`, `owner_unit = player_unit`). Incompatible with `Lone Wolf`.",
    20: "`adamant_stamina_spent_replenish_toughness`: Restores `10%` Toughness over `3s` per `1` Stamina spent.",
    21: "`adamant_limit_dmg_taken_from_hits`: Caps maximum Health damage taken from any single incoming hit at `50`.",
    22: "`player_toughness_damage_reduction_node_buff_medium_1`: Passive `+10%` Toughness Damage Reduction (`toughness_damage_taken_modifier`).",
    23: "`adamant_armor`: Flat `+25` Max Toughness.",
    24: "`adamant_ammo_belt`: `+25%` Ammo Capacity.",
    25: "`adamant_rebreather`: `+20%` Corruption Resistance and `+75%` reduced damage from Toxic Gas.",
    26: "`adamant_hitting_multiple_gives_tdr`: Any attack (`target_number == 3`, melee/ranged/explosion/companion) grants `+20%` TDR (`0.8` multiplier) for `5s`.",
    27: "`player_ranged_damage_node_buff_medium_1`: Passive `+10%` `ranged_damage`.",
    28: "`player_melee_damage_node_buff_medium_1`: Passive `+10%` `melee_damage`.",
    29: "`adamant_disable_companion_buff` + `adamant_grenade_replenishment`: Disables Cyber-Mastiff (`special_rule: disable_companion`, locking 13 companion nodes) for permanent `+20%` Damage, `+10%` Attack Speed, `+15%` TDR, `+1` Blitz charge, and passive Blitz regen (`45s` Grenade / `90s` Shock Mine).",
    30: "`special_rule: adamant_forceful_toughness_regen`: Adds `+0.5%` Toughness/s per Forceful stack (up to `5%/s` at 10 stacks).",
    31: "`special_rule: adamant_forceful_stun_immune`: At 10 Forceful stacks (and for `3s` after dropping below 10), grants `stun_immune`, `slowdown_immune`, and `block_unblockable` during Perfect Blocks.",
    32: "`special_rule: adamant_forceful_offensive`: At 10 Forceful stacks (+`3s` linger), grants `+10%` Attack Speed and `+50%` Cleave.",
    33: "`special_rule: adamant_forceful_ability_strength`: Using Combat Ability spends all Forceful stacks for `+2.5%` Strength per stack (`12s`, max `+25%`) and pauses Forceful stack gain until stacks clear.",
    34: "`adamant_forceful_stagger`: Triggers an AoE stagger burst upon reaching `0` or `10` Forceful stacks (`5s` separate internal cooldowns).",
    35: "`adamant_dog_pounces_bleed_nearby`: Applies `6` Bleed stacks to enemies knocked back by Cyber-Mastiff's Pounce. Incompatible with `Lone Wolf`.",
    36: "`adamant_damage_reduction_after_elite_kill`: `on_kill` (Elite/Specialist) sets `damage_taken_multiplier = 0.75` (`+25%` All-DR) for `5s`.",
    37: "`adamant_staggers_reduce_damage_taken` -> `adamant_staggers_reduce_damage_taken_buff`: `on_staggering_hit` grants `1` stack (`5` vs Ogryn/Monster, cap `5`, `8s`) of `damage_taken_multiplier = 0.97` (`~14.1%` All-DR at 5 stacks), cleared only when receiving/blocking a melee hit.",
    38: "`player_cleave_node_buff_medium_1`: Passive `+25%` Cleave (`max_hit_mass_attack_modifier`).",
    39: "`player_impact_node_buff_medium_1`: Passive `+25%` Impact (`impact_modifier`).",
    40: "`special_rule: adamant_stance_ammo_from_reserve`: During `Castigator's Stance`, Ranged Kills refill `10%` of clip (rounded up) from reserve (`last_ammo_t = t` per-frame gate; `ammo_icd = 1.5s` unapplied in Lua).",
    41: "`special_rule: adamant_stance_elite_kills_stack_damage`: During `Castigator's Stance`, Elite/Specialist kills stack `+7.5%` Damage (`max 6`, `12s`).",
    42: "`adamant_hunt_stance_dog_bloodlust`: During `Castigator's Stance`, Cyber-Mastiff gains `+75%` Damage. Incompatible with `Lone Wolf`.",
    43: "`special_rule: adamant_drone_buff_talent`: Upgrades `Nuncio-Aquila` ally aura with `+30%` TDR, `+30%` Revive Speed, and `+10%` Attack Speed.",
    44: "`special_rule: adamant_drone_debuff_talent`: Upgrades `Nuncio-Aquila` enemy debuff with `-25%` Melee Damage and `+25%` time between melee attacks.",
    45: "`adamant_charge_toughness_buff`: `Break the Line` restores `20%` Toughness and `15%` Stamina per Elite/Specialist/Monstrosity hit (capped at `100%` Toughness / `75%` Stamina).",
    46: "`adamant_charge_cooldown_buff`: At end of `Break the Line`, refunds `1s` per Elite/Specialist/Monstrosity hit and `0.5s` per other enemy hit (max `5s`).",
    47: "`adamant_charge_increased_distance`: Adds `+3.75m` `lunge_distance` to `Break the Line` (`3.75m` base -> `7.5m` total).",
    48: "`adamant_plasteel_plates`: Flat `+25` Max Toughness.",
    49: "`adamant_dog_applies_brittleness`: Cyber-Mastiff `initial_pounce` hits apply `6` stacks of Brittleness (`15%` team armor reduction). Incompatible with `Lone Wolf`.",
    50: "`adamant_dodge_grants_damage`: Successful Dodge grants `+15%` Damage for `5s`.",
    51: "`adamant_stacking_weakspot_strength`: Weakspot hits stack `+2%` Weakspot Strength (`max 8` = `+16%`, `10s`).",
    52: "`adamant_elite_special_kills_reload_speed`: Elite/Specialist kill grants `+20%` Reload Speed on your next reload.",
    53: "`adamant_movement_speed_on_block`: Despite its internal template name, `check_proc_func = CheckProcFunctions.on_ranged_hit` grants `+15%` `movement_speed` for `3s` on Ranged Hit.",
    54: "`adamant_elite_special_kills_offensive_boost`: Elite/Specialist kill grants `+10%` Damage and `+10%` Movement Speed for `4s`.",
    55: "`adamant_cleave_after_push`: Pushing grants `+75%` Cleave for `5s`.",
    56: "`adamant_shield_plates`: Block restores `15%` Toughness over `3s`; Perfect Block restores `10%` Toughness instantly (`1s` CD).",
    57: "`adamant_heavy_attacks_increase_damage`: Heavy Melee Attack grants `+15%` Damage for `5s`.",
    58: "`adamant_dog_damage_after_ability`: Using your Combat Ability grants Cyber-Mastiff `+50%` Damage for `12s`. Incompatible with `Lone Wolf`.",
    59: "`adamant_melee_attacks_on_staggered_rend`: Passive `+15%` Melee Rending (`rending_multiplier`) against Staggered enemies.",
    60: "`special_rule: adamant_terminus_warrant_cdr_talent`: Spending `20` Terminus Warrant stacks grants `+33%` Ability Cooldown Regen for `12s`.",
    61: "`special_rule: adamant_terminus_warrant_support_talent`: Spending Terminus Warrant stacks restores `+1%` Toughness per stack (up to `20%`) to you and Coherency allies.",
    62: "`special_rule: adamant_execution_order_crit`: Killing a Marked Enemy grants `+10%` Crit Chance and `+25%` Crit Damage for `8s`.",
    63: "`special_rule: adamant_execution_order_cdr`: Killing a Marked Enemy grants `+50%` Ability Cooldown Regen for `8s`.",
    64: "`special_rule: adamant_execution_order_rending`: Killing a Marked Enemy grants `+10%` Rending for `8s`.",
    65: "`special_rule: adamant_execution_order_permastack`: Killing a Marked Enemy grants permanent mission-long `+1%` Damage vs Monstrosities (`damage_vs_monsters = 0.01`) and `damage_taken_vs_monsters = 0.99` per stack (cap `30`).",
    66: "`adamant_pinning_dog_bonus_moving_towards`: `on_player_companion_pounce` grants `+10%` Damage and `+10%` Movement Speed for `5s`. Incompatible with `Lone Wolf`.",
    67: "`adamant_crit_chance_on_kill`: Kills grant `+2%` Crit Chance (`max 8` = `+16%`, `10s`).",
    68: "`adamant_crits_rend`: Ranged Critical Strikes gain `+20%` Rending.",
    69: "`adamant_companion_focus_ranged` (`dog_1` exclusive): Cyber-Mastiff prioritizes Ranged Enemies and deals `+50%` Damage to them. Incompatible with `Lone Wolf`.",
    70: "`adamant_companion_focus_elite` (`dog_1` exclusive): Cyber-Mastiff prioritizes Elites & Specialists and deals `+25%` Damage to them. Incompatible with `Lone Wolf`.",
    71: "`adamant_dodge_improvement`: `+1` Effective Dodge and `+25%` Dodge Duration (`0.2s` -> `0.25s`).",
    72: "`adamant_monster_hunter`: Passive `+20%` Damage to Ogryns and Monstrosities.",
    73: "`adamant_first_melee_hit_increased_damage`: First target hit by each Melee swing takes `+15%` Melee Damage and `+30%` Impact.",
    74: "`adamant_pinning_dog_elite_damage`: Killing a Pounced Elite or Specialist grants `+15%` Damage vs Elites & Specialists for `8s`. Incompatible with `Lone Wolf`.",
    75: "`adamant_increased_damage_to_high_health`: Passive `+15%` Damage to Enemies above `75%` Health.",
    76: "`adamant_pinning_dog_kills_buff_allies`: Killing Pounced Targets grants you and Allies in Coherency `+20%` TDR and `2%` Toughness/s (`10%` total) for `5s`. Incompatible with `Lone Wolf`.",
    77: "`adamant_sprinting_sliding` + `adamant_sprinting_sliding_kills`: `+5%` Sprint Speed for `5s` after Sliding, and `+5%` Stamina on Kill (`0.75s` CD).",
    78: "`special_rule: adamant_terminus_warrant_upgrade_talent`: Spending `20` Terminus Warrant stacks grants `+10%` Attack Speed and `+10%` Crit Chance for `12s`.",
    79: "`adamant_ranged_damage_on_melee_stagger`: Melee Staggering Hits grant `+15%` Ranged Damage for `5s`.",
    80: "`adamant_clip_size`: `+15%` Clip Size (rounded up).",
    81: "`adamant_damage_vs_suppressed`: Passive `+25%` Damage vs Suppressed Enemies.",
    82: "`adamant_stacking_damage`: Successful attacks grant `+2%` Damage (`max 5` = `+10%`, `5s`).",
    83: "`adamant_staggered_enemies_deal_less_damage`: Enemies staggered by Melee, Pushes, or Break the Line direct impacts deal `-20%` Damage for `5s`.",
    84: "`adamant_melee_weakspot_hits_count_as_stagger`: Melee Weakspot hits make the enemy count as Staggered for `4s` (enabling stagger-conditional talents).",
    85: "`adamant_staggering_increases_damage_taken`: `on_melee_stagger_hit` and `on_push_hit` apply `adamant_staggering_enemies_take_more_damage` (`+15%` `melee_damage_taken_modifier` for `5s`).",
    86: "`adamant_perfect_block_damage_boost`: Passive `-15%` Block Cost (`0.85`), and Perfect Block grants `+15%` Damage & `+15%` Attack Speed for `8s`.",
}

ALERTS: dict[int, list[dict[str, str]]] = {
    3: [
        {
            "level": "hidden",
            "text": "Auto-marks enemies within `40m` inside a `120°` frontal cone (`dot > 0.5`) with line of sight: Monstrosities and Captains/Twins mark instantly, while Elites/Specialists have a `3s` mark cooldown (`target_time = 3`).",
        },
        {
            "level": "hidden",
            "text": "Despite saying \"after attacking a Marked Enemy\", `on_hit` requires `damage_profile.initial_pounce` (regular Cyber-Mastiff bites do not grant +150% dog damage), and `on_minion_death` is empty so teammate kills on your Marked target grant nothing.",
        },
    ],
    4: [
        {
            "level": "hidden",
            "text": "Spending even `1` stack triggers the full 12s base buff (`+10%` Strength / `+20%` TDR or `+50%` Cleave & Suppression), but swapping back cancels the base buff immediately (`finish = true`); 20-stack subnodes (`Obstinate`, `Writ of Judgement`) persist across swaps. Shotgun/shotpistol pellets deduplicate per target per shot.",
        },
    ],
    5: [
        {
            "level": "hidden",
            "text": "Forceful gains at most 1 stack per swing (`target_number > 1` returns early), excludes Cyber-Mastiff hits, stacks `damage_taken_multiplier = 0.975` multiplicatively (~22.4% All-DR at 10 stacks), has a `0.25s` stack-loss ICD ignoring blocked/0-damage hits, and refreshes its 5s timer when a stack is removed.",
        },
    ],
    9: [
        {
            "level": "hidden",
            "text": "During Break the Line's lunge (`adamant_charge_passive_buff`), you also gain `count_as_blocking_vs_ranged`, `count_as_dodge_vs_chaos_hound_pounce`, and `count_as_dodge_vs_netgunner`.",
        },
    ],
    11: [
        {
            "level": "hidden",
            "text": "`adamant_hunt_stance` applies `damage_taken_multiplier = 0.3` (70% All-Damage Reduction to Toughness and Health) and secretly adds `adamant_hunt_stance_linger_dr` (`2s`) on exit — giving 12s total of 70% All-DR with Sprinting re-enabled during the final 2s.",
        },
    ],
    15: [
        {
            "level": "hidden",
            "text": "`adamant_multiple_hits_attack_speed` checks `params.target_number == 3`, requiring a single melee cleave sweep to hit at least 3 targets.",
        },
    ],
    18: [
        {
            "level": "hidden",
            "text": "`adamant_staggers_replenish_toughness` returns early if `params.target_number > 1` and ignores `on_push_hit` — capping recovery at 7.5% per swing and failing if target #1 was not staggered even when secondary cleaved targets were.",
        },
    ],
    19: [
        {
            "level": "hidden",
            "text": "Tooltip says \"Enemies it attacks\", but `adamant_dog_attacks_electrocute` checks `damage_profile.companion_pounce` — regular Cyber-Mastiff bites do not electrocute; only Pounce attacks apply the 5s Electrocution.",
        },
    ],
    26: [
        {
            "level": "hidden",
            "text": "`adamant_hitting_multiple_gives_tdr` checks `params.target_number == 3` on `on_hit` with no `attack_type` or companion exclusion — shotgun/shotpistol cleave, grenades, Break the Line, and Cyber-Mastiff pounce knockbacks hitting 3+ enemies all proc +20% TDR.",
        },
    ],
    29: [
        {
            "level": "note",
            "text": "Lone Wolf (`adamant_disable_companion`) bidirectionally locks all 13 Cyber-Mastiff talents (`1`, `6`, `13`, `19`, `35`, `42`, `49`, `58`, `66`, `69`, `70`, `74`, `76`), while `Execution Order` (`3`) and `62`–`65` remain usable solo.",
        },
    ],
    31: [
        {
            "level": "hidden",
            "text": "`adamant_forceful_stun_immune` and its 3s linger buff also grant undocumented `slowdown_immune` (Slowdown Immunity) alongside Stun Immunity and `block_unblockable` Perfect Blocks.",
        },
    ],
    37: [
        {
            "level": "hidden",
            "text": "Applies general `damage_taken_multiplier = 0.97` (~14.1% multiplicative All-DR at 5 stacks) and only exits on `attack_type == \"melee\"` (including blocked melee hits) — mitigating Ranged, Fire, and Explosion damage for the full 8s without losing stacks. Cyber-Mastiff staggers also build stacks.",
        },
    ],
    40: [
        {
            "level": "bug",
            "text": "`talent_settings` defines `ammo_icd = 1.5`, but `templates.adamant_hunt_stance` writes `template_data.last_ammo_t = t` instead of `t + ammo_icd` — leaving no 1.5s cooldown after the current simulation frame.",
        },
    ],
    45: [
        {
            "level": "hidden",
            "text": "`adamant_charge_toughness_buff` tallies unique Elite/Specialist/Monstrosity hits during the lunge and only replenishes Toughness and Stamina at `on_lunge_end`, not mid-charge.",
        },
    ],
    47: [
        {
            "level": "bug",
            "text": "Tooltip prints `+7.5 meters` because `format_values.distance` sums `distance_increase + range` (`3.75 + 3.75`), whereas `adamant_charge_increased_distance` actually adds `+3.75m` to Break the Line's `3.75m` base distance (`7.5m` total).",
        },
    ],
    49: [
        {
            "level": "hidden",
            "text": "Tooltip says \"applies on attack\", but `adamant_dog_applies_brittleness` checks `damage_profile.initial_pounce` — regular Cyber-Mastiff bites do not apply Brittleness; only the initial Pounce impact applies 6 stacks.",
        },
    ],
    53: [
        {
            "level": "note",
            "text": "Despite its internal Lua name (`adamant_movement_speed_on_block`), March procs on `CheckProcFunctions.on_ranged_hit`, matching its in-game tooltip.",
        },
    ],
    60: [
        {
            "level": "hidden",
            "text": "`adamant_terminus_warrant_cdr_buff` restores `+0.33s` cooldown on discrete `1.0s` ticks (`t > fixed_t + 1`) over `12s` (~3.63s unrefreshed) and persists even if you swap weapons again.",
        },
    ],
    63: [
        {
            "level": "hidden",
            "text": "`adamant_execution_order_cdr` restores `+0.5s` cooldown on discrete `1.0s` ticks (`t > fixed_t + 1`) over `8s`, so an unrefreshed single proc typically lands 7 ticks (`3.5s` refunded instead of `4.0s`).",
        },
    ],
    65: [
        {
            "level": "note",
            "text": "Keeping Protocol uses `monster_damage_taken_multiplier = 0.99` per stack (~26.0% multiplicative DR vs Monstrosities at 30 stacks); raw localization had a `+100%` formatting typo.",
        },
    ],
    66: [
        {
            "level": "note",
            "text": "Despite internal template ID `adamant_pinning_dog_bonus_moving_towards`, Lua grants unconditional +10% Damage and +10% Movement Speed for 5s on `on_player_companion_pounce` regardless of facing or movement direction.",
        },
    ],
    74: [
        {
            "level": "hidden",
            "text": "Listens to `proc_events.on_kill` while `victim_unit == template_data.pounced_unit`: teammate kills on your Cyber-Mastiff's pinned target do not trigger it, nor do enemies killed outright on initial pounce impact before pinning begins.",
        },
    ],
    76: [
        {
            "level": "hidden",
            "text": "Like `Target Selection` (`74`), `adamant_pinning_dog_kills_buff_allies` listens to personal/companion `on_kill` while actively pinning — if an ally lands the killing blow on the pounced target, Canine Morale does not proc.",
        },
    ],
    78: [
        {
            "level": "note",
            "text": "`adamant_talents.lua` retains unused `format_values` (`rending = +15%`, `crit_damage = +25%`, `weakspot_damage = +25%`), while live `adamant_terminus_warrant_upgrade_stat_buff` grants +10% Melee/Ranged Attack Speed and +10% Crit Chance for 12s (persisting across swaps).",
        },
    ],
    82: [
        {
            "level": "hidden",
            "text": "`adamant_stacking_damage` has no `attacker_is_my_companion` exclusion (`target_number == 1` only), so Cyber-Mastiff attacks automatically build and maintain your +10% Damage stacks.",
        },
    ],
    85: [
        {
            "level": "hidden",
            "text": "`adamant_staggering_enemies_take_more_damage` reuses Ogryn's `Hard Knocks` tooltip key and applies `melee_damage_taken_modifier = +0.15` (Melee Damage Taken only, benefiting all allies; also procs on staggering Pushes).",
        },
    ],
}

PRESETS: list[dict[str, Any]] = [
    {
        "id": "houndmaster-execution-order",
        "name": "Houndmaster (Execution Order)",
        "tagline": (
            "30/30 Cyber-Mastiff Hunter · Castigator's Stance + Bloodlust (+75% Dog Damage) · "
            "Part of the Squad · Full Execution Order + Serrated Maw (6 Brittleness)"
        ),
        "keystone": "Execution Order",
        "pickedIds": [
            54, 35, 16, 13, 27, 22,
            6,
            23, 19, 76, 36, 1,
            48, 70, 38,
            11, 41, 42,
            50, 67, 74, 49, 51, 68,
            3, 62, 63, 64, 65, 66,
        ],
    },
    {
        "id": "lone-wolf-terminus",
        "name": "Lone Wolf Enforcer (Terminus Warrant)",
        "tagline": (
            "30/30 Solo Hybrid · Lone Wolf (+20% Dmg / +10% AS / +15% TDR + Shock Mine Regen) · "
            "Nuncio-Aquila + Inspiring Recitation · Full 20-Stack Terminus Warrant"
        ),
        "keystone": "Terminus Warrant",
        "pickedIds": [
            14, 15, 17, 18, 20, 22,
            12,
            23, 24, 36, 2,
            48, 29, 38, 39,
            10, 43, 44,
            82, 71, 25, 80, 53, 81, 75, 72,
            4, 60, 61, 78,
        ],
    },
    {
        "id": "juggernaut-forceful",
        "name": "Riot Bulwark (Forceful)",
        "tagline": (
            "30/30 Frontline Stagger Tank · Break the Line + Kill Order · Breaking Dissent · "
            "True Grit (50 HP Hit Cap) · Full 10-Stack Forceful + Concussive"
        ),
        "keystone": "Forceful",
        "pickedIds": [
            15, 18, 86, 56, 28, 22,
            7,
            23, 84, 26, 8,
            48, 69, 39,
            9, 45, 46, 58,
            37, 73, 55, 57, 21, 59,
            5, 30, 31, 32, 33, 34,
        ],
    },
]
