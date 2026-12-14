"""
Sanctuary Vault — Veteran (`veteran`, 77 nodes) Class Specification.

Compiled by `scripts/compile_class_vault.py veteran` into `src/data/veteran_vault.json`.
"""
from __future__ import annotations

META = {
    "displayName": "Veteran",
    "patch": "1.14.1",
    "layoutMode": "columns",
    "baseStats": {
        "health": 150,
        "toughness": 100,
        "stamina": 2,
        "critChance": 10,
        "wounds": 3,
    },
    "branchLabels": [
        {"label": "Marksman's Focus", "x": 680, "y": 2535},
        {"label": "Focus Target!", "x": 1055, "y": 2535},
        {"label": "Weapons Specialist", "x": 1400, "y": 2535},
    ],
}

EXTRA_KEYWORDS: dict[str, tuple[str, str, str, str, str]] = {}
EXTRA_MULTIPLICATIVE: set[str] = set()
EXTRA_EFFECT_FEEDS_TRIGGER: dict[str, list[str]] = {}
EXTRA_KEYWORD_CAVEATS: dict[str, list[str]] = {}

# Clean up xsSplater numeric prefixes ("1 - ", "2 - ") and raw dev names
NAME_OVERRIDES: dict[int, str] = {
    0: "Veteran Base Kit (Volley Fire)",
    20: "Toughness Boost",
    21: "Low Profile",
    27: "Enhanced Target Priority",
    29: "Counter-Fire",
    31: "Hunter's Resolve",
    38: "Only In Death Does Duty End",
    39: "Demolition Stockpile",
    42: "Marksman",
    46: "Duty and Honour",
    47: "Overwatch",
    56: "Duck and Dive",
    58: "Close Quarters Killzone",
    60: "The Bigger They Are...",
    62: "Chink in their Armour",
    63: "Tunnel Vision",
    64: "Long Range Assassin",
    66: "On Your Toes",
    67: "Always Prepared",
    68: "Invigorated",
    70: "Target Down!",
    71: "Redirect Fire!",
    72: "Focused Fire",
    75: "Melee Damage Boost",
    76: "Toughness Damage Reduction",
}

# Fix unresolved Lua expressions, loc_ keys, and xsSplater mismatches
DESC_OVERRIDES: dict[int, str] = {
    0: (
        "Base Veteran Combat Ability (Volley Fire, 25s cooldown): Enter Ranged Stance for 6s, "
        "instantly equipping your Ranged weapon with +25% Ranged Damage, +25% Ranged Weakspot Damage, "
        "+50% Ranged Stagger, reduced Sway/Spread/Recoil, and Suppression Immunity. "
        "Base Stats: 150 Health · 100 Toughness · 2 Stamina · 10% Base Crit Chance."
    ),
    6: (
        "• +5% Maximum Toughness replenished on any Kill.\n"
        "• Procs on Melee, Ranged, Explosion, and DoT kills."
    ),
    9: (
        "Throw a Smoke Grenade (3 charges) that explodes after 1.5s and creates a lingering 5.5m Smoke cloud for 15s, "
        "blocking enemy line of sight and reducing sight range of enemies inside.\n"
        "• Has no effect on Bombers, Mutants, or Poxbursters."
    ),
    10: (
        "Enter Stealth for 8s (40s cooldown): restore 100% Toughness, gain +25% Movement Speed, and +30% Damage "
        "(damage bonus lingers for 8s after leaving Stealth). Exiting Stealth suppresses nearby enemies; attacking ends Stealth."
    ),
    19: (
        "Repeated hits on the same target apply 1 stack of Brittleness (+2.5% armor reduction per stack) for 5s, "
        "stacking up to 16 times (+40% team-wide armor reduction)."
    ),
    20: "• +25 Maximum Toughness.",
    25: (
        "Augmented Volley Fire (25s cooldown): Enter Ranged Stance for 6s, instantly equipping your Ranged weapon with "
        "+25% Ranged Damage, +25% Ranged Weakspot Damage, +100% Ranged Stagger, -60% Sway, -38% Spread, -24% Recoil, "
        "10% Toughness/s, and Suppression Immunity. Highlights human-sized Elites & Specialists within 50m; "
        "killing an outlined enemy refreshes duration by 6s."
    ),
    27: "• Executioner's Stance outlines all Specials and human-sized Elites for Allies in Coherency for 6 seconds.",
    29: "• Executioner's Stance also outlines Scab/Dreg Stalkers and Scab Shooters.",
    30: (
        "On Ranged Weakspot Kill:\n"
        "• Replenish 15% Toughness.\n"
        "• Gain +10% Toughness Damage Reduction for 8 seconds (stacks up to 3 times)."
    ),
    34: (
        "• Krak Grenade: +75% explosion Damage.\n"
        "• Shredder Frag Grenade: +25% explosion Damage and +25% Radius (does not buff Bleed).\n"
        "• Smoke Grenade: +100% Duration (15s → 30s)."
    ),
    37: (
        "Restore 100% Toughness and stagger all enemies within 9m (40s cooldown).\n"
        "• Holding the ability button previews range; cancel by blocking."
    ),
    38: "• Voice of Command revives Knocked Down Allies within its radius (+50% Cooldown, -33% Radius).",
    39: "• Replenish 1 Grenade every 60 seconds (Shredder Frag / Smoke) or every 90 seconds (Krak Grenade).",
    40: (
        "• Medi-Packs gain +100% Healing Speed, replenish 10% Toughness/s, and cleanse Corruption up to the next Wound.\n"
        "• Ammo Crates also restore Grenades."
    ),
    42: "• +20% Weakspot Strength (Power) for 10s on Combat Ability use (triggers on leaving Stealth with Infiltrate).",
    46: (
        "• Voice of Command also grants +75 Yellow Toughness (overshield) to you and Allies in Coherency for 10 seconds."
    ),
    49: (
        "• +10% Ranged Damage within 12.5m, scaling linearly up to +25% Ranged Damage at 30m+."
    ),
    50: "• +50% Weapon & Item Swap Speed.",
    51: (
        "While Aiming with Stamina > 0: +25% Critical Hit Chance, -60% Sway, -19% Spread, -12% Recoil.\n"
        "• Drains 0.33 Stamina/s and 0.1 Stamina per shot. Has no effect on Plasma Gun."
    ),
    53: (
        "• Replenish 0.5% Ammo for you and Allies in Coherency when any of you kill an Elite or Specialist (5s cooldown).\n"
        "• Does not stack with another Veteran's Survivalist aura."
    ),
    54: (
        "Throw a Shredder Frag Grenade (3 charges, 1.7s fuse, 10m radius) that deals high Stagger and applies "
        "6 stacks of Bleed to all enemies hit (up to 16 max Bleed stacks)."
    ),
    56: (
        "• +5% Movement Speed.\n"
        "• Dodging, Sprinting, or Sliding to avoid a ranged attack restores +30% Stamina (3s cooldown)."
    ),
    58: (
        "• +15% Damage for 10s to enemies within 12.5m on Combat Ability use (scales down linearly to 0% at 30m; "
        "triggers on leaving Stealth with Infiltrate). Applies to explosions and DoTs."
    ),
    59: "• +25% Magazine / Clip Size.",
    60: (
        "• Executioner's Stance also outlines Ogryns (Bulwarks, Crushers, Reapers), Captains, and Monstrosities, "
        "increases base duration to 9s, and grants +25% Damage vs Ogryns & Monstrosities."
    ),
    61: (
        "Ranged Weakspot kills grant 3 stacks of Focus (max 10, lasts 5s, refreshed on Weakspot hit, decays 1 at a time).\n"
        "Each stack grants +7.5% Ranged Finesse Strength and +1% Reload Speed (up to +75% Finesse / +10% Reload)."
    ),
    65: (
        "Melee kills grant Ranged Specialist stacks (max 10); Ranged kills grant Melee Specialist (max 1).\n"
        "• Wielding Ranged activates Ranged Specialist for 10s: +2% Reload Speed & +2% Ranged Attack Speed per stack "
        "(up to +20%), plus +33% Ranged Crit Chance on next shot (guaranteed crit at 3+ stacks).\n"
        "• Wielding Melee activates Melee Specialist for 10s: +15% Melee Attack Speed, +10% Dodge Speed & Distance."
    ),
    68: (
        "• Activating Melee Specialist restores 20% Stamina and grants 25% Stamina Cost Reduction for 3 seconds."
    ),
    69: (
        "Gain 1 Focus Target stack every 1.5s (max 4). Tagging an enemy applies all stacks for 25s and resets you to 1.\n"
        "• Tagged enemy takes +5% Damage per stack (up to +20% at 4 stacks, or +30% with Focused Fire)."
    ),
    75: "• +10% Melee Damage.",
    76: "• +10% Toughness Damage Reduction.",
}

# Trigger -> Effect pairs for every non-start node (76 nodes)
# Tuple format: (trigger_id, effect_id, concise_condition, numeric_value_or_None, unit_or_None)
PAIRS: dict[int, list[tuple[str, str, str, float | int | None, str | None]]] = {
    1: [
        ("elite_special_kill", "cooldown_reduction", "5% chance to replenish 1 Grenade on Elite/Special kill (self or Coherency ally)", 5, "%"),
        ("coherency", "cooldown_reduction", "Triggers from allies in Coherency killing Elites/Specials", None, None),
    ],
    2: [
        ("reload_swap", "ammo_reload", "+25% Reload Speed when reloading a non-empty clip", 25, "%"),
    ],
    3: [
        ("elite_special_kill", "ammo_reload", "+30% Reload Speed on next reload after Elite/Special kill", 30, "%"),
    ],
    4: [
        ("weakspot", "damage_bonus", "+30% Melee & Ranged Weakspot Damage", 30, "%"),
    ],
    5: [
        ("always_on", "crit_chance", "+10% Melee Critical Hit Chance", 10, "%"),
        ("always_on", "damage_bonus", "+25% Melee Finesse Bonus", 25, "%"),
    ],
    6: [
        ("melee_kill", "toughness_replenish", "+5% Max Toughness on any Kill (melee, ranged, explosion, DoT)", 5, "%"),
        ("ranged_kill", "toughness_replenish", "+5% Max Toughness on Ranged Kill", 5, "%"),
    ],
    7: [
        ("sprint", "damage_bonus", "+6.25% Base Damage per stack (4 stacks = +25% for 10s) after Sprint/Slide", 25, "%"),
    ],
    8: [
        ("crit", "damage_bonus", "+20% Damage for 6s on Melee Critical Hit", 20, "%"),
    ],
    9: [
        ("blitz_grenade", "mobility_utility", "Smoke cloud (15s, 5.5m) blocks enemy line of sight & suppresses shooters", None, None),
    ],
    10: [
        ("combat_ability", "mobility_utility", "8s Stealth + 25% Movement Speed (40s CD)", 25, "%"),
        ("combat_ability", "damage_bonus", "+30% Damage during Stealth and for 8s after leaving", 30, "%"),
        ("combat_ability", "toughness_replenish", "100% Toughness restored on Stealth activation", 100, "%"),
        ("combat_ability", "stagger_suppress", "Exiting Stealth suppresses nearby enemies", None, None),
    ],
    11: [
        ("revive_assist", "mobility_utility", "+20% Movement Speed when moving toward downed/disabled ally", 20, "%"),
        ("revive_assist", "team_utility", "+20% Revive & Assist Speed; revived ally gains +33% DR for 5s", 20, "%"),
        ("revive_assist", "immunities", "Stun Immunity while moving toward downed/disabled ally", None, None),
    ],
    12: [
        ("always_on", "cooldown_reduction", "+1 Max Grenade capacity", 1, "grenade"),
        ("blitz_grenade", "cooldown_reduction", "20% chance to throw a bonus Grenade for free", 20, "%"),
    ],
    13: [
        ("always_on", "rending", "+10% Rending to all weapons", 10, "%"),
    ],
    14: [
        ("coherency", "mobility_utility", "+7.5% Movement Speed Aura for self & Coherency allies", 7.5, "%"),
        ("coherency", "team_utility", "Coherency Movement Speed Aura", None, None),
    ],
    15: [
        ("dodge", "crit_chance", "+5% Crit Chance per stack (5 stacks = +25% for 8s) on successful Dodge", 25, "%"),
    ],
    16: [
        ("melee_kill", "damage_bonus", "+25% Ranged Damage for 6s on Melee Kill", 25, "%"),
        ("ranged_kill", "damage_bonus", "+25% Melee Damage for 6s on Ranged Kill", 25, "%"),
    ],
    17: [
        ("melee_hit", "bleed", "2 Bleed stacks on Melee Hit (max 16 stacks)", 2, "stacks"),
    ],
    18: [
        ("always_on", "attack_speed", "+10% Melee Attack Speed", 10, "%"),
    ],
    19: [
        ("melee_hit", "brittleness", "1 stack (+2.5%) Brittleness per consecutive hit (max 16 = +40% for 5s)", 40, "%"),
        ("ranged_hit", "brittleness", "1 stack (+2.5%) Brittleness per consecutive shot (max 16 = +40% for 5s)", 40, "%"),
    ],
    20: [
        ("always_on", "max_stats", "+25 Maximum Toughness", 25, "Toughness"),
    ],
    21: [
        ("combat_ability", "mobility_utility", "-90% Threat generation for 10s on leaving Stealth", 90, "%"),
    ],
    22: [
        ("always_on", "toughness_replenish", "+5% Toughness/s while avoiding melee hits/blocks for 5s", 5, "%/s"),
    ],
    23: [
        ("reload_swap", "crit_chance", "+10% Ranged Crit Chance for the first 20% of magazine after Reload", 10, "%"),
    ],
    24: [
        ("always_on", "damage_bonus", "+15% Base Ranged Damage while avoiding melee hits/blocks for 8s", 15, "%"),
    ],
    25: [
        ("combat_ability", "damage_bonus", "+25% Ranged Damage & +25% Ranged Weakspot Damage for 6s (25s CD)", 25, "%"),
        ("combat_ability", "stagger_suppress", "+100% Ranged Stagger strength during Stance", 100, "%"),
        ("combat_ability", "ammo_reload", "-60% Sway, -38% Spread, -24% Recoil & instant Ranged equip", None, None),
        ("combat_ability", "toughness_replenish", "10% Toughness/s during Executioner's Stance", 10, "%/s"),
        ("combat_ability", "immunities", "Suppression Immunity during Executioner's Stance", None, None),
        ("elite_special_kill", "cooldown_reduction", "Killing an outlined enemy refreshes Stance duration by 6s", None, None),
    ],
    26: [
        ("crit", "ammo_reload", "Critical shots with Las weapons consume 0 Ammo", None, None),
    ],
    27: [
        ("combat_ability", "team_utility", "Shares Executioner's Stance Elite/Special outlines with Coherency allies for 6s", None, None),
    ],
    28: [
        ("always_on", "cleave_impact", "+50% Ranged Cleave", 50, "%"),
    ],
    29: [
        ("combat_ability", "cooldown_reduction", "Adds Scab/Dreg Stalkers & Shooters to Executioner's Stance outline/refresh pool", None, None),
    ],
    30: [
        ("weakspot", "toughness_replenish", "+15% Toughness on Ranged Weakspot Kill", 15, "%"),
        ("weakspot", "tdr", "+10% Toughness DR per stack for 8s on Ranged Weakspot Kill (3 stacks ≈ 27.1%)", 27.1, "%"),
    ],
    31: [
        ("combat_ability", "tdr", "+50% Toughness Damage Reduction for 10s on leaving Stealth", 50, "%"),
    ],
    32: [
        ("always_on", "ammo_reload", "+25% Maximum Reserve Ammo", 25, "%"),
    ],
    33: [
        ("coherency", "team_utility", "+50% Coherency Radius; 20% of your Toughness replenished is shared with Allies", 50, "%"),
        ("coherency", "toughness_replenish", "Shares 20% of all Toughness replenishment with Coherency allies", 20, "%"),
    ],
    34: [
        ("blitz_grenade", "damage_bonus", "+75% Krak Damage / +25% Frag Damage & Radius / +100% Smoke Duration", 75, "%"),
    ],
    35: [
        ("elite_special_kill", "cooldown_reduction", "+100% Combat Ability Cooldown Regen for 3s on Specialist Kill", 100, "%"),
    ],
    36: [
        ("blitz_grenade", "damage_bonus", "Anti-armor sticky Krak Grenade (3 charges, 2400–500 base dmg, sticks to Flak/Carapace/Unyielding)", None, None),
        ("blitz_grenade", "stagger_suppress", "High Stagger vs all enemies including Monstrosities", None, None),
    ],
    37: [
        ("combat_ability", "toughness_replenish", "100% Toughness restored on Voice of Command activation (40s CD)", 100, "%"),
        ("combat_ability", "stagger_suppress", "Staggers all enemies within 9m", None, None),
    ],
    38: [
        ("combat_ability", "team_utility", "Voice of Command revives Knocked Down allies in radius (+50% CD, -33% radius)", None, None),
    ],
    39: [
        ("always_on", "cooldown_reduction", "Passively replenishes 1 Grenade every 60s (Frag/Smoke) or 90s (Krak)", None, None),
    ],
    40: [
        ("always_on", "team_utility", "Upgrades Medi-Packs (+100% heal speed, 10% Toughness/s, Corruption cleanse) & Ammo Crates (restore Grenades)", None, None),
        ("always_on", "corruption_defense", "Medi-Packs cleanse Corruption up to the next Wound", None, None),
    ],
    41: [
        ("coherency", "damage_bonus", "+7.5% Damage Aura for self & Coherency allies", 7.5, "%"),
        ("coherency", "team_utility", "Coherency Damage Aura", None, None),
    ],
    42: [
        ("combat_ability", "strength", "+20% Weakspot Strength (Power) for 10s on Combat Ability use", 20, "%"),
    ],
    43: [
        ("ranged_kill", "team_utility", "Allies within 8m of Ranged Kill victim gain 15% Toughness & +15% Base Damage for 6s", 15, "%"),
        ("ranged_kill", "toughness_replenish", "Replenishes 15% Toughness to allies within 8m of Ranged Kill", 15, "%"),
    ],
    44: [
        ("coherency", "damage_bonus", "2.5% chance on Ally Kill for +20% Base Damage for 8s", 20, "%"),
        ("coherency", "cleave_impact", "2.5% chance on Ally Kill for +20% Melee Impact & Suppression for 8s", 20, "%"),
    ],
    45: [
        ("elite_special_kill", "toughness_replenish", "10% instant Toughness + 20% over 10s (30% total) on Elite/Special Kill", 30, "%"),
    ],
    46: [
        ("combat_ability", "yellow_toughness", "+75 Yellow Toughness (overshield) for 10s to self & Coherency allies", 75, "Toughness"),
        ("combat_ability", "team_utility", "Grants +75 Yellow Toughness to Coherency allies", None, None),
    ],
    47: [
        ("combat_ability", "cooldown_reduction", "+1 Combat Ability charge (+33% Cooldown)", 1, "charge"),
    ],
    48: [
        ("coherency", "tdr", "+11% Toughness DR per Ally in Coherency (up to +33% at 3 allies)", 33, "%"),
    ],
    49: [
        ("ranged_hit", "damage_bonus", "+10% Ranged Damage within 12.5m, scaling linearly to +25% at 30m+", 25, "%"),
    ],
    50: [
        ("always_on", "ammo_reload", "+50% Weapon & Item Swap Speed", 50, "%"),
    ],
    51: [
        ("spend_stamina", "crit_chance", "+25% Ranged Crit Chance while ADS with Stamina > 0 (drains 0.33/s + 0.1/shot)", 25, "%"),
        ("spend_stamina", "ammo_reload", "-60% Sway, -19% Spread, -12% Recoil while ADS with Stamina > 0", None, None),
    ],
    52: [
        ("always_on", "damage_bonus", "+20% Damage vs Ogryns and Monstrosities", 20, "%"),
    ],
    53: [
        ("elite_special_kill", "ammo_reload", "0.5% Ammo restored to self & Coherency allies on Elite/Special Kill (5s CD)", 0.5, "%"),
        ("coherency", "team_utility", "Team-wide Ammo restoration Aura on Elite/Special Kill", None, None),
    ],
    54: [
        ("blitz_grenade", "bleed", "Applies 6 Bleed stacks in 10m blast radius (3 charges)", 6, "stacks"),
        ("blitz_grenade", "stagger_suppress", "High Stagger explosion across 10m radius", None, None),
    ],
    55: [
        ("always_on", "damage_bonus", "+15% Base Damage vs Elite Enemies", 15, "%"),
    ],
    56: [
        ("always_on", "mobility_utility", "+5% Movement Speed", 5, "%"),
        ("dodge", "block_stamina", "+30% Stamina restored when dodging/sprinting/sliding ranged attacks (3s CD)", 30, "%"),
    ],
    57: [
        ("always_on", "tdr", "+50% Toughness Damage Reduction while above 75% Toughness", 50, "%"),
    ],
    58: [
        ("combat_ability", "damage_bonus", "+15% Damage within 12.5m for 10s on Combat Ability use (scales to 0% at 30m)", 15, "%"),
    ],
    59: [
        ("always_on", "ammo_reload", "+25% Magazine / Clip Size", 25, "%"),
    ],
    60: [
        ("combat_ability", "damage_bonus", "+25% Damage vs Ogryns & Monstrosities; outlines them & extends Stance to 9s", 25, "%"),
    ],
    61: [
        ("weakspot", "strength", "3 Focus stacks on Ranged Weakspot Kill (max 10): +7.5% Ranged Finesse/stack (+75% at 10)", 75, "%"),
        ("weakspot", "ammo_reload", "+1% Reload Speed per Focus stack (up to +10% at 10 stacks)", 10, "%"),
    ],
    62: [
        ("weakspot", "rending", "+15% Rending while at 10+ Focus stacks", 15, "%"),
    ],
    63: [
        ("weakspot", "toughness_replenish", "+4% Toughness Replenishment per Focus stack (+40% at 10, +60% at 15)", 40, "%"),
        ("weakspot", "block_stamina", "+10% Stamina restored on Ranged Weakspot Kill", 10, "%"),
    ],
    64: [
        ("weakspot", "strength", "+5 Max Focus stacks (10 → 15, up to +112.5% Ranged Finesse & +15% Reload)", 37.5, "%"),
    ],
    65: [
        ("melee_kill", "attack_speed", "Ranged Specialist on Melee Kill (max 10): +2% Ranged Attack Speed/stack (+20% for 10s)", 20, "%"),
        ("melee_kill", "ammo_reload", "+2% Reload Speed per Ranged Specialist stack (up to +20% for 10s)", 20, "%"),
        ("melee_kill", "crit_chance", "+33% Ranged Crit Chance per stack on next shot (100% crit at 3+ stacks)", 100, "%"),
        ("ranged_kill", "attack_speed", "Melee Specialist on Ranged Kill: +15% Melee Attack Speed for 10s", 15, "%"),
        ("ranged_kill", "mobility_utility", "+10% Dodge Speed & Dodge Distance for 10s during Melee Specialist", 10, "%"),
        ("reload_swap", "crit_chance", "Swapping weapons activates stocked Ranged / Melee Specialist buffs", None, None),
    ],
    66: [
        ("reload_swap", "toughness_replenish", "20% Toughness restored on activating Melee or Ranged Specialist (3s CD each)", 20, "%"),
    ],
    67: [
        ("reload_swap", "ammo_reload", "Activating Ranged Specialist reloads 3.3% missing clip from reserves per stack (up to 33%)", 33, "%"),
    ],
    68: [
        ("reload_swap", "block_stamina", "Activating Melee Specialist restores 20% Stamina & grants 25% Stamina Cost Reduction for 3s", 25, "%"),
    ],
    69: [
        ("tag_ping", "damage_bonus", "Tagged enemy takes +5% Damage per stack for 25s (max 4 stacks = +20%, team-wide)", 20, "%"),
        ("tag_ping", "team_utility", "Highlights tagged enemy yellow & amplifies all team damage against them", None, None),
    ],
    70: [
        ("tag_ping", "toughness_replenish", "5% Toughness per Focus Target stack to self & Coherency allies on tagged kill", 20, "%"),
        ("tag_ping", "block_stamina", "5% Stamina per Focus Target stack to self & Coherency allies on tagged kill", 20, "%"),
    ],
    71: [
        ("tag_ping", "damage_bonus", "+2.5% Damage per Focus Target stack for 10s to self & Coherency allies on tagged kill", 10, "%"),
        ("tag_ping", "team_utility", "Grants team-wide Coherency damage buff when tagged enemy dies", None, None),
    ],
    72: [
        ("tag_ping", "damage_bonus", "+2 Max Focus Target stacks (4 → 6, up to +30% damage taken debuff)", 10, "%"),
    ],
    73: [
        ("always_on", "stagger_suppress", "+75% Ranged Attack Suppression", 75, "%"),
    ],
    74: [
        ("ranged_hit", "damage_bonus", "+30% Ranged Flanking / Backstab Damage", 30, "%"),
    ],
    75: [
        ("always_on", "damage_bonus", "+10% Melee Damage", 10, "%"),
    ],
    76: [
        ("always_on", "tdr", "+10% Toughness Damage Reduction", 10, "%"),
    ],
}

# Concise 1–3 line engine summaries per non-stat node
CODEX: dict[int, str] = {
    1: "`veteran_aura_gain_grenade_on_elite_kill`: 5% proc chance on `on_minion_death` for Elite/Special kills by self or Coherency allies (works solo too).",
    2: "`veteran_reload_speed_on_non_empty_clip`: +25% `reload_speed` while magazine > 0; also speeds up Combat Shotgun special-shell loading.",
    3: "`veteran_reload_speed_on_elite_kill`: Grants +30% `reload_speed` on Elite/Special kill; consumed upon completing a reload.",
    4: "`veteran_increased_weakspot_damage`: Unconditional +30% `weakspot_damage` for both melee and ranged attacks.",
    5: "`veteran_increased_melee_crit_chance_and_melee_finesse`: Unconditional +10% `melee_critical_strike_chance` and +25% `melee_finesse_modifier_bonus`.",
    6: "`veteran_all_kills_replenish_bonus_toughness`: `proc_events.on_kill` restores 5% max Toughness on any kill source (melee, ranged, explosion, DoT).",
    7: "`veteran_damage_after_sprinting_buff`: Up to 4 stacks (+6.25% each = +25% base damage, 10s duration) built while sprinting or sliding.",
    8: "`veteran_melee_crits_increase_damage`: +20% `damage` for 6s on melee critical strike.",
    9: "`veteran_smoke_grenade`: 3 base charges; 1.5s fuse spawns 5.5m smoke cloud for 15s (30s with Grenade Tinkerer) blocking enemy LoS.",
    10: "`veteran_invisibility`: 40s CD, 8s Stealth, 100% Toughness restore, +25% move speed, +30% damage lingering 8s post-Stealth (`veteran_damage_bonus_leaving_invisibility`).",
    11: "`veteran_increased_move_speed_when_moving_towards_disabled_allies`: +20% move/revive/assist speed + stun immunity toward downed allies; revived ally gets 33% DR for 5s.",
    12: "`veteran_extra_grenade` + `veteran_extra_grenade_throw_chance`: +1 max grenade charge and 20% chance to toss a free second grenade.",
    13: "`veteran_rending_bonus`: Unconditional +10% `rending_multiplier` across all weapons.",
    14: "`veteran_movement_speed_coherency`: Aura granting +7.5% `movement_speed` in Coherency (non-stacking with other Veterans).",
    15: "`veteran_dodging_crit_buff`: +5% `critical_strike_chance` per stack (max 5 = +25%, 8s) on successful dodge.",
    16: "`veteran_melee_kills_grant_range_damage` / `veteran_ranged_kills_grant_melee_damage`: +25% opposite-slot damage for 6s on melee or ranged kill.",
    17: "`veteran_hits_cause_bleed`: Applies 2 Bleed stacks on melee hit (capped at 16 stacks, 1.5s duration, 0.5s tick).",
    18: "`veteran_attack_speed`: Unconditional +10% `melee_attack_speed`.",
    19: "`veteran_consecutive_hits_apply_rending`: Consecutive hits on the same living target apply `rending_debuff` (+2.5% Brittleness/stack, max 16 = +40%, 5s). Ignores DoT/buff damage.",
    21: "`veteran_reduced_threat_generation`: -90% threat multiplier for 10s after exiting Infiltrate Stealth.",
    22: "`veteran_toughness_regen_out_of_melee`: Restores 5% Toughness/s when no melee hit has been taken or blocked in the last 5s.",
    23: "`veteran_bonus_crit_chance_on_ammo`: +10% `ranged_critical_strike_chance` while magazine is in the top 20% after reload.",
    24: "`veteran_ranged_power_out_of_melee`: +15% base ranged damage when no melee hit has been taken or blocked in the last 8s.",
    25: "`veteran_combat_ability_increased_ranged_and_weakspot_damage_outlines`: 25s CD, 6s Ranged Stance (+25% ranged & weakspot dmg, +100% stagger, 10% Toughness/s, suppression immune). Outlined kills refresh 6s.",
    26: "`veteran_no_ammo_consumption_on_lasweapon_crit`: Critical hits with Las-family weapons consume 0 ammo.",
    27: "Special rule `veteran_combat_ability_coherency_outlines`: Shares Executioner's Stance outlines with allies in Coherency for 6s.",
    28: "`veteran_increased_ranged_cleave`: Unconditional +50% ranged hit-mass cleave.",
    29: "Special rule `veteran_combat_ability_ranged_roamer_outlines`: Adds Scab/Dreg Stalkers & Shooters to Executioner's Stance outline targets (mutually exclusive with The Bigger They Are).",
    30: "`veteran_ranged_weakspot_toughness_recovery` + `veteran_ranged_weakspot_toughenss_buff`: 15% Toughness + 10% TDR (`toughness_damage_taken_multiplier = 0.9`, 3 stacks, 8s) on ranged weakspot kill.",
    31: "`veteran_toughness_bonus_leaving_invisibility`: +50% TDR for 10s after leaving Infiltrate Stealth.",
    32: "`veteran_ammo_increase`: +25% max reserve ammo (rounded down).",
    33: "`veteran_share_toughness_gained`: +50% Coherency radius and shares 20% of all Toughness you replenish to allies in Coherency.",
    34: "`veteran_improved_grenades`: Buffs Krak (+75% dmg), Shredder Frag (+25% dmg & radius, not Bleed), and Smoke (+100% duration to 30s).",
    35: "`veteran_combat_ability_cooldown_reduction_on_elite_kills`: Despite internal name, triggers on Specialist kills for +100% ability cooldown regen for 3s.",
    36: "`veteran_krak_grenade`: 3 base charges; 1s fuse sticky anti-armor grenade (2400–500 base damage, 5m radius, high stagger).",
    37: "`veteran_combat_ability_shout`: 40s CD; restores 100% Toughness and staggers all enemies within 9m.",
    38: "`veteran_combat_ability_revive_nearby_allies`: Voice of Command revives downed allies in range at the cost of +50% cooldown and -33% radius.",
    39: "`veteran_grenade_replenishment`: Passively regenerates 1 grenade every 60s (Frag/Smoke) or 90s (Krak).",
    40: "`veteran_better_deployables`: Upgrades deployed Medi-Packs (+100% heal speed, 10% Toughness/s, Corruption cleanse to next wound) and Ammo Crates (refill grenades).",
    41: "`veteran_damage_coherency`: Aura granting +7.5% damage in Coherency (non-stacking with other Veterans).",
    42: "`veteran_increased_weakspot_power_after_combat_ability`: +20% weakspot strength (power) for 10s on Combat Ability activation (post-Stealth for Infiltrate).",
    43: "`veteran_replenish_toughness_of_ally_close_to_victim`: Ranged kills grant allies within 8m of the victim 15% Toughness and +15% base damage for 6s.",
    44: "`veteran_allies_kills_damage_buff`: 2.5% chance on ally kill for +20% base damage, melee impact, and suppression for 8s.",
    45: "`veteran_toughness_on_elite_kill`: Elite/Special kill restores 10% Toughness instantly plus 2%/s over 10s (30% total).",
    46: "`veteran_combat_ability_increase_toughness_to_coherency`: Voice of Command adds +75 Yellow Toughness (overshield) for 10s to self and Coherency allies.",
    47: "`veteran_combat_ability_extra_charge`: +1 Combat Ability charge with +33% cooldown (charges recharge sequentially).",
    48: "`veteran_toughness_damage_reduction_per_ally_in_coherency`: +11% TDR per ally in Coherency (max +33% with 3 allies).",
    49: "`veteran_increase_ranged_far_damage`: +10% ranged damage within 12.5m, scaling linearly up to +25% at 30m+.",
    50: "`veteran_reduce_swap_time`: +50% wield/swap speed across weapons, grenades, stimms, and deployables.",
    51: "`veteran_ads_stamina_boost`: While ADS with Stamina > 0: +25% crit chance, -60% sway, -19% spread, -12% recoil; drains 0.33 Stamina/s + 0.1/shot (no effect on Plasma Gun).",
    52: "`veteran_big_game_hunter`: +20% damage vs Ogryns and Monstrosities (does not apply to Captains/Twins).",
    53: "`veteran_aura_gain_ammo_on_elite_kill_improved`: Coherency aura restoring 0.5% reserve ammo on Elite/Special kill by any ally in Coherency (5s global ICD).",
    54: "`veteran_frag_grenade_bleed`: 3 base charges; 1.7s fuse, 10m radius, high stagger, applies 6 Bleed stacks to all targets hit.",
    55: "`veteran_increase_elite_damage`: Unconditional +15% base damage vs Elite enemies.",
    56: "`veteran_stamina_on_ranged_dodges`: Passive +5% move speed; dodging/sprinting/sliding ranged fire restores 30% Stamina (3s ICD).",
    57: "`veteran_tdr_on_high_toughness`: +50% Toughness Damage Reduction while current Toughness is above 75%.",
    58: "`veteran_increased_close_damage_after_combat_ability`: +15% damage within 12.5m (tapers to 0% at 30m) for 10s on Combat Ability use (applies to DoTs & explosions).",
    59: "`veteran_clip_size`: Unconditional +25% `clip_size_modifier`.",
    60: "`veteran_combat_ability_increased_damage_vs_ogryn_and_monsters`: Adds Ogryns, Captains & Monstrosities to Executioner's Stance outlines, extends duration to 9s, +25% dmg vs Ogryns/Monstrosities (exclusive with Counter-Fire).",
    61: "`veteran_snipers_focus`: Ranged weakspot kills grant 3 Focus stacks (max 10, 5s duration, refreshes on weakspot hit, decays 1 at a time): +7.5% ranged finesse & +1% reload per stack.",
    62: "`veteran_snipers_focus_rending_buff`: Grants +15% `rending_multiplier` while at 10 or more Focus stacks.",
    63: "Special rule `veteran_snipers_focus_toughness_bonus`: +4% Toughness replenishment per Focus stack and +10% Stamina restored on ranged weakspot kills.",
    64: "Special rule `veteran_snipers_focus_increased_stacks`: Raises Focus cap from 10 to 15 stacks (up to +112.5% ranged finesse and +15% reload speed).",
    65: "`veteran_weapon_switch_passive_buff`: Melee kills stack Ranged Specialist (max 10: +2% reload & ranged attack speed/stack, +33% crit on next shot for 10s); Ranged kills grant Melee Specialist (+15% melee attack speed, +10% dodge speed/distance for 10s).",
    66: "Special rule `veteran_weapon_switch_replenish_toughness`: Restores 20% Toughness on activating Melee or Ranged Specialist (3s ICD each).",
    67: "Special rule `veteran_weapon_switch_replenish_ammo`: Activating Ranged Specialist auto-reloads 3.3% missing clip per stack from reserves (max 33%, rounded up).",
    68: "`veteran_weapon_switch_melee_stamina_reduction`: Activating Melee Specialist restores 20% Stamina and grants 25% Stamina cost reduction (`stamina_cost_multiplier = 0.75`) for 3s.",
    69: "`veteran_improved_tag` + `veteran_improved_tag_debuff`: Gains 1 stack every 1.5s (max 4); tagging applies all stacks for 25s (+5% team-wide damage taken per stack).",
    70: "Special rule `veteran_improved_tag_dead_bonus`: Killing a Focus-tagged enemy restores 5% Toughness & 5% Stamina per stack to self & Coherency allies.",
    71: "`veteran_improved_tag_allied_buff`: Killing a Focus-tagged enemy grants +2.5% damage per stack for 10s to self & Coherency allies.",
    72: "Special rule `veteran_improved_tag_more_damage`: Raises Focus Target cap from 4 to 6 stacks (up to +30% damage taken debuff).",
    73: "`veteran_increase_suppression`: Unconditional +75% ranged attack suppression.",
    74: "`veteran_flanking_damage`: +30% damage on ranged flanking/backstab attacks.",
}

ALERTS: dict[int, list[dict[str, str]]] = {
    43: [
        {
            "level": "note",
            "text": "Only ONE Ally Benefits — `veteran_replenish_toughness_of_ally_close_to_victim` proc_func loops `side.valid_player_units` and picks only the single NEAREST ally within 8m of the victim (excluding you); the tooltip's plural \"Allies\" is misleading. Requires `on_ranged_kill`.",
        },
    ],
    44: [
        {
            "level": "hidden",
            "text": "Procs on ANY Kill Not Made By You — `veteran_allies_kills_chance_to_trigger_increased_damage` listens to `on_minion_death` and only checks `attacking_unit ~= self`, so ally DoTs, explosive barrels, bots, and environmental deaths all roll the 2.5% chance. Buff refreshes (`max_stacks = 1`, `refresh_duration_on_stack`).",
        },
    ],
    30: [
        {
            "level": 'note',
            "text": '10% TDR per stack (multiplicative) — Lua `toughness_damage_taken_multiplier = 0.9` grants 10% TDR per stack (up to 3 stacks ≈ 27.1% TDR), not +90%.',
        },
    ],
    35: [
        {
            "level": 'note',
            "text": 'Specialists only (despite internal name) — Internal template `veteran_combat_ability_cooldown_reduction_on_elite_kills` triggers on Specialist kills only.',
        },
    ],
    51: [
        {
            "level": 'note',
            "text": "No effect on Plasma Gun — Deadshot's ADS crit and handling bonuses do not apply to the Plasma Gun (no true ADS state).",
        },
    ],
    56: [
        {
            "level": 'hidden',
            "text": 'Hidden 3s Internal Cooldown — `veteran_stamina_on_ranged_dodges` has `cooldown_duration = 3` in Lua, which is not mentioned in the in-game tooltip.',
        },
    ],
}

# 3 verified 30/30 presets — one for each Keystone & Combat Ability
PRESETS: list[dict[str, object]] = [
    {
        "id": "squad-leader-focus",
        "name": "Squad Leader (Focus Target!)",
        "tagline": "30/30 Havoc Team Anchor · Voice of Command + Duty and Honour (+75 Yellow Toughness) · Survivalist Aura · 6-Stack Focus Target!",
        "keystone": "Focus Target!",
        "pickedIds": [
            # Top (6 pts): Confirmed Kill, Out for Blood, One Motion, Close Order Drill, Shredder Frag, Demolition Stockpile
            45, 6, 50, 48, 54, 39,
            # Mid (7 pts): Grenadier, Superiority Complex, Iron Will, Field Improvisation, Catch a Breath, Survivalist, TDR +10%
            12, 55, 57, 40, 22, 53, 76,
            # Bridge & Ability (4 pts): Toughness +25, Voice of Command, Duty and Honour, Tactical Awareness
            20, 37, 46, 35,
            # Lower Passives (9 pts): Close Quarters Killzone, Demolition Team, Precision Strikes, Bring it Down!, Rending Strikes, Born Leader, Reciprocity, Desperado, Onslaught
            58, 1, 4, 52, 13, 33, 15, 5, 19,
            # Keystone (4 pts): Focus Target!, Target Down!, Redirect Fire!, Focused Fire
            69, 70, 71, 72,
        ],
    },
    {
        "id": "executioner-marksman",
        "name": "Sharpshooter (Marksman's Focus)",
        "tagline": "30/30 Long-Range Specialist · Executioner's Stance + The Bigger They Are · 15-Stack Marksman's Focus + Deadshot + Shock Trooper",
        "keystone": "Marksman's Focus",
        "pickedIds": [
            # Top (6 pts): Exhilarating Takedown, Confirmed Kill, Volley Adept, Longshot, Close Order Drill, Krak Grenade
            30, 45, 3, 49, 48, 36,
            # Mid (7 pts): Demolition Stockpile, Superiority Complex, Iron Will, Withering Fire, Opening Salvo, Catch a Breath, Survivalist
            39, 55, 57, 28, 23, 22, 53,
            # Bridge & Ability (6 pts): TDR +10%, Executioner's Stance, Enhanced Target Priority, The Bigger They Are, Marksman, Tactical Awareness
            76, 25, 27, 60, 42, 35,
            # Lower Passives (7 pts): Precision Strikes, Deadshot, Fully Loaded, Lock and Load, Kill Zone, Shock Trooper, Bring it Down!
            4, 51, 32, 59, 24, 26, 52,
            # Keystone (4 pts): Marksman's Focus, Chink in their Armour, Tunnel Vision, Long Range Assassin
            61, 62, 63, 64,
        ],
    },
    {
        "id": "commando-specialist",
        "name": "Commando (Weapons Specialist)",
        "tagline": "30/30 Hybrid Skirmisher · Infiltrate + Hunter's Resolve · Shredder Frag + Grenade Tinkerer · Full Weapons Specialist Loop",
        "keystone": "Weapons Specialist",
        "pickedIds": [
            # Top (6 pts): Out for Blood, Confirmed Kill, One Motion, Tactical Reload, Close Order Drill, Shredder Frag
            6, 45, 50, 2, 48, 54,
            # Mid (7 pts): Demolition Stockpile, Grenade Tinkerer, Trench Fighter Drill, Iron Will, Serrated Blade, Catch a Breath, Close and Kill
            39, 34, 18, 57, 17, 22, 14,
            # Bridge & Ability (6 pts): Melee Dmg +10%, Infiltrate, Hunter's Resolve, Low Profile, Close Quarters Killzone, Tactical Awareness
            75, 10, 31, 21, 58, 35,
            # Lower Passives (7 pts): Demolition Team, Reciprocity, Desperado, Exploit Weakness, Skirmisher, Agile Engagement, Onslaught
            1, 15, 5, 8, 7, 16, 19,
            # Keystone (4 pts): Weapons Specialist, On Your Toes, Always Prepared, Invigorated
            65, 66, 67, 68,
        ],
    },
]
