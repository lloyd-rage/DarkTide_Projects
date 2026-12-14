"""
Sanctuary Vault — Ogryn (`ogryn`) Class Specification.

Compiles with `scripts/raw_db/ogryn_digest.json` via:
    python scripts/compile_class_vault.py ogryn
"""
from __future__ import annotations

META = {
    "displayName": "Ogryn",
    "patch": "1.14.1",
    "layoutMode": "columns",
    "baseStats": {
        "health": 300,
        "toughness": 125,
        "stamina": 4,
        "critChance": 2.5,
        "wounds": 4,
    },
    "branchLabels": [
        {"label": "SKULLBREAKER · HEAVY HITTER", "x": 680, "y": 1772},
        {"label": "BULWARK · FEEL NO PAIN", "x": 1040, "y": 1772},
        {"label": "GUNLUGGER · BURST LIMITER", "x": 1400, "y": 1772},
    ],
}

EXTRA_KEYWORDS: dict[str, tuple[str, str, str, str, str]] = {}
EXTRA_MULTIPLICATIVE: set[str] = set()
EXTRA_EFFECT_FEEDS_TRIGGER: dict[str, list[str]] = {}
EXTRA_KEYWORD_CAVEATS: dict[str, list[str]] = {}

AUTO_ACCEPT_SUGGESTED_STATS = False

NAME_OVERRIDES: dict[int, str] = {
    20: "Found Some More!",
    27: "Pained Outburst",
    28: "Strongest!",
    29: "Toughest!",
    30: "Maximum Firepower",
    31: "Good Shootin'",
    32: "Bulletstorm",
    33: "Toughness Damage Reduction",
    46: "Stomping Boots",
    47: "Pulverise",
    48: "Go again!",
    49: "Hail of Fire",
    50: "Light 'em Up",
    51: "Valuable Distraction",
    53: "Bullet Bravado",
    56: "No Pain!",
    57: "Trample",
    58: "That One Didn't Count",
    73: "Heat of Battle",
    74: "Back Off!",
    75: "Don't Feel a Thing",
    76: "Great Cleaver",
    77: "Unstoppable",
    78: "Impactful",
    79: "Just Getting Started",
    81: "Bigger Box of Hurt",
}

DESC_OVERRIDES: dict[int, str] = {
    7: (
        "• +10% Melee Attack Damage for you and Allies in Coherency.\n"
        "• Augmented version of Intimidating Presence.\n"
        "• Also buffs Melee Special actions of Ripper Guns, Grenadier Gauntlet, Rumbler, Twin-Linked Stubbers, and Kickback.\n"
        "• Does not stack with the same Aura from another Ogryn."
    ),
    12: (
        "Throw a box of Grenades with great strength to deal High Damage to a Single Enemy.\n"
        "Hitting an Enemy causes the box to break open, releasing 6 grenades around the target.\n"
        "• Augmented version of Big Box of Hurt (3 max charges).\n"
        "• Impact base Damage: 1850; high Stagger against all enemies including Monstrosities.\n"
        "• Replenishes all boxes per Grenade pickup."
    ),
    13: (
        "Throw an Ogryn-sized Frag Grenade (1 max charge).\n"
        "• Fuse time: 2 seconds. Explosion radius: 16 meters.\n"
        "• Base Damage: 1500–1250; high Stagger against all enemies including Monstrosities.\n"
        "• Instakills most enemies except Maulers, Crushers, Bulwarks, Pack Masters, Captains/Twins, and Monstrosities."
    ),
    20: "• Replenishes 1% of your Maximum Ammo Reserve every 15 seconds.",
    26: (
        "Hitting enemies with Melee attacks grants Heavy Hitter Stacks (up to 8 Stacks):\n"
        "• Light attacks: 1 Stack; Heavy attacks: 2 Stacks.\n"
        "• Each Stack lasts 7.5 seconds and grants +3% Melee Damage (up to +24%).\n"
        "• Generates 1 or 2 Stacks per swing, not per enemy hit."
    ),
    27: (
        "When Feel No Pain reaches 5 Stacks or below (30s cooldown), you unleash a staggering shockwave and replenish:\n"
        "• +50% Toughness.\n"
        "• Shockwave radius: 2.5 meters (staggers all enemies except Mutants, Monstrosities, and Captains/Twins)."
    ),
    28: (
        "Pushing enemies restores:\n"
        "• 1 Stack of Feel No Pain.\n"
        "• Restores 1 Stack per Push that hits at least 1 enemy."
    ),
    29: (
        "Feel No Pain grants an additional, per Stack:\n"
        "• +2.5% Toughness Replenishment (up to +25% bonus; +55% total at 10 Stacks)."
    ),
    33: "• +10% Toughness Damage Reduction.",
    34: (
        "On Damage Taken by you or Allies in Coherency, gain 1 Stack (up to 5 Stacks, 10s duration):\n"
        "• +2% Strength per Stack (up to +10%).\n"
        "• At Maximum Stacks: +15% Toughness Damage Reduction."
    ),
    43: (
        "Taunt Enemies within 12 meters, forcing them to attack only you for 15 seconds.\n"
        "• The Taunt pulse repeats after 3 seconds and after 6 seconds.\n"
        "• Base Cooldown: 50 seconds."
    ),
    44: (
        "Charge forward 24 meters with great force, knocking back and Staggering Enemies, and gain for 5 seconds:\n"
        "• +25% Attack Speed and +25% Movement Speed.\n"
        "• Augmented version of Bull Rush. Base Cooldown: 25 seconds.\n"
        "• Stops only at Monstrosities."
    ),
    45: (
        "Swaps to your Ranged Weapon, reloads it, and grants for 12 seconds:\n"
        "• +15% Close Range Damage (max within 12.5m, linear falloff to 30m),\n"
        "• +25% Rate of Fire, +65% Reload Speed, and -50% Braced Movement Speed penalty.\n"
        "• 50% of Ammo consumed while active is returned to your Reserve when finished.\n"
        "• Base Cooldown: 60 seconds."
    ),
    46: "• +10% Toughness replenished per Enemy Hit with Indomitable.",
    47: (
        "• 5 Stacks of Bleed are applied to enemies hit by Indomitable.\n"
        "• Can apply Bleed through Bulwark shields and Captain/Twin Void shields."
    ),
    48: "Staggering an Enemy replenishes:\n• 1.5% Cooldown of your Loyal Protector.",
    49: (
        "While Point-Blank Barrage is active, your Ranged Attacks gain:\n"
        "• +15% Ranged Damage and\n"
        "• +15% Ranged Rending."
    ),
    50: (
        "While Point-Blank Barrage is active, Ranged Attacks apply:\n"
        "• 4 Stacks of Burn (up to 16 Max Stacks)."
    ),
    51: (
        "Enemies affected by Loyal Protector are debuffed for 15 seconds:\n"
        "• +20% Damage Taken from all sources (1.2x multiplier).\n"
        "• Enemies Taunted by Attention Seeker do not receive this debuff."
    ),
    53: (
        "While Point-Blank Barrage is active, replenish:\n"
        "• +2.5% Toughness per Shot fired and\n"
        "• +15% Toughness per Reload."
    ),
    54: (
        "Toss a Big Rock at a Single Enemy (4 max charges; regenerates 1 rock every 45 seconds).\n"
        "• Impact base Damage: 1200; high Stagger against standard enemies (and Monstrosities on Weakspot).\n"
        "• Ogryn cannot pick up Grenade ammo."
    ),
    55: (
        "Blocking Melee/Ranged attacks or Pushing enemies Taunts them for 8 seconds, forcing Ranged enemies into Melee.\n"
        "• Does not affect Monstrosities (affects Captains and Twins)."
    ),
    56: (
        "Loyal Protector and its repeat pulses replenish:\n"
        "• 10% Toughness instantly.\n"
        "• Each enemy hit grants a Stack (up to 20 Stacks for 3.25s), replenishing 0.5% Toughness/s per Stack (up to 10%/s)."
    ),
    57: (
        "For each Enemy hit by Indomitable, gain 1 Stack of Trample for 10 seconds:\n"
        "• +2.5% Damage per Stack (up to 20 Stacks / +50%)."
    ),
    58: (
        "Big Friendly Rock replenishes 1 Charge if you hit a Weakspot or hit no enemies.\n"
        "• Cooldown: 5 seconds."
    ),
    69: (
        "While bracing your Ranged Weapon you gain:\n"
        "• -60% Weapon Sway, -20% Spread, and -15% Recoil,\n"
        "• Drains 0.5 Stamina per second."
    ),
    73: "Burst Limiter Override also grants, per Stack:\n• +1.5% Fire Rate (up to +15% at 10 Stacks).",
    75: "Heavy Hitter also grants, per Stack:\n• +1.25% Toughness Damage Reduction (up to +10% at 8 Stacks).",
    76: "Heavy Hitter also grants, per Stack:\n• +12.5% Melee Cleave (up to +100% at 8 Stacks).",
    77: (
        "Heavy Hitter also grants, per Stack:\n"
        "• +15% Toughness Replenishment from Melee Kills (up to +120% at 8 Stacks, boosting base 5% to 11%)."
    ),
    78: "Heavy Hitter also grants, per Stack:\n• +7.5% Melee Impact (up to +60% at 8 Stacks).",
    79: "While Heavy Hitter is at 8 Stacks, gain:\n• +10% Attack Speed.",
    83: "• +3% Ranged Damage on Melee Kill for 10 seconds (up to 5 Stacks / +15%).",
}

# Every non-root node (1..86): (trigger, effect, condition, value, unit)
PAIRS: dict[int, list[tuple[str, str, str, float | int | None, str | None]]] = {
    1: [
        ("melee_hit", "toughness_replenish", "Multi-enemy Light melee sweep restores 5% Toughness", 5, "%"),
        ("heavy_attack", "toughness_replenish", "Multi-enemy Heavy melee sweep restores 15% Toughness", 15, "%"),
    ],
    2: [
        ("melee_hit", "toughness_replenish", "Single-enemy Light melee hit restores 5% Toughness", 5, "%"),
        ("heavy_attack", "toughness_replenish", "Single-enemy Heavy melee hit restores 15% Toughness", 15, "%"),
    ],
    3: [
        ("coherency", "toughness_replenish", "+100% Coherency Toughness Regeneration rate", 100, "%"),
    ],
    4: [
        ("reload_swap", "ammo_reload", "+20% Reload Speed when reloading an empty clip", 20, "%"),
    ],
    5: [
        ("melee_hit", "damage_bonus", "+3% Melee Damage per enemy hit on previous sweep (up to 10 stacks = +30%)", 30, "%"),
    ],
    6: [
        ("always_on", "damage_bonus", "+30% Damage vs Ogryn enemies and Plague Ogryn", 30, "%"),
        ("always_on", "all_dr", "+30% Damage Reduction vs Ogryn enemies and Plague Ogryn", 30, "%"),
    ],
    7: [
        ("coherency", "damage_bonus", "+10% Melee Damage for you and Allies in Coherency", 10, "%"),
        ("coherency", "team_utility", "Shares Bonebreaker's Aura with Allies in Coherency", None, None),
    ],
    8: [
        ("coherency", "damage_bonus", "+20% Damage vs Suppressed enemies for you and Allies in Coherency", 20, "%"),
        ("always_on", "stagger_suppress", "+25% Suppression dealt", 25, "%"),
        ("coherency", "team_utility", "Shares Coward Culling aura with Allies in Coherency", None, None),
    ],
    9: [
        ("coherency", "toughness_replenish", "+20% Toughness Replenishment for you and Allies in Coherency", 20, "%"),
        ("coherency", "team_utility", "Shares Stay Close! aura with Allies in Coherency", None, None),
    ],
    10: [
        ("always_on", "cleave_impact", "+25% Melee Impact", 25, "%"),
        ("stagger_push", "block_stamina", "Staggering an enemy with Melee/Push restores 5% Stamina (0.75s CD)", 5, "%"),
    ],
    11: [
        ("melee_hit", "damage_bonus", "Enemies hit by Melee take +15% Damage for 5s", 15, "%"),
    ],
    12: [
        ("blitz_grenade", "damage_bonus", "Throw box (1850 base impact) releasing 6 cluster grenades (3 charges)", None, None),
        ("blitz_grenade", "stagger_suppress", "High Stagger vs all enemies including Monstrosities", None, None),
    ],
    13: [
        ("blitz_grenade", "damage_bonus", "Ogryn-sized Frag Grenade (16m radius, 1500–1250 base damage, 1 charge)", None, None),
        ("blitz_grenade", "stagger_suppress", "Massive AoE Stagger vs all enemies including Monstrosities", None, None),
    ],
    14: [
        ("health_pool", "toughness_replenish", "While below 50% Health: +100% Toughness Replenishment", 100, "%"),
    ],
    15: [
        ("melee_hit", "bleed", "Light Melee Hit applies +1 Bleed stack (max 16)", 1, "stacks"),
        ("heavy_attack", "bleed", "Heavy Melee Hit applies +4 Bleed stacks (max 16)", 4, "stacks"),
    ],
    16: [
        ("stagger_push", "damage_bonus", "Enemies Staggered by Melee/Push take +15% Melee Damage for 5s", 15, "%"),
    ],
    17: [
        ("ranged_kill", "mobility_utility", "+20% Movement Speed for 3s on Ranged Kill", 20, "%"),
    ],
    18: [
        ("always_on", "ammo_reload", "+25% Maximum Ammo Reserve", 25, "%"),
    ],
    19: [
        ("melee_hit", "ammo_reload", "Hitting 3+ enemies grants +15% Reload Speed on next reload", 15, "%"),
        ("ranged_hit", "ammo_reload", "Hitting 3+ enemies grants +15% Reload Speed on next reload", 15, "%"),
    ],
    20: [
        ("always_on", "ammo_reload", "Replenishes 1% Maximum Ammo Reserve every 15s", 1, "%"),
    ],
    21: [
        ("ranged_hit", "ammo_reload", "15% Lucky Bullet chance to not consume ammo on Ranged Attacks", 15, "%"),
        ("ranged_kill", "damage_bonus", "+2% Ranged Damage per stack on Ranged Kill (max 10 = +20%, 10s)", 20, "%"),
    ],
    22: [
        ("revive_assist", "all_dr", "+20% Damage Reduction per downed/incapacitated ally within 20m (up to 60%)", 60, "%"),
    ],
    23: [
        ("always_on", "tdr", "+3% Toughness DR per Feel No Pain stack (10 stacks, ~26.3% multiplicative)", 26.3, "%"),
        ("always_on", "toughness_replenish", "+3% Toughness Replenishment per Feel No Pain stack (up to +30%)", 30, "%"),
        ("damage_taken", "tdr", "Taking unblocked enemy damage removes 1 stack (1s ICD; regenerates 1/2s)", None, None),
    ],
    24: [
        ("heavy_attack", "damage_bonus", "Charging Heavy builds up to 4 stacks: +7.5% Damage/stack (+30% max)", 30, "%"),
        ("heavy_attack", "cleave_impact", "Charging Heavy builds up to 4 stacks: +7.5% Impact/stack (+30% max)", 30, "%"),
    ],
    25: [
        ("target_burning", "all_dr", "+5% All-Damage Resistance per Bleeding enemy in melee range (max 6 = +30%)", 30, "%"),
    ],
    26: [
        ("melee_hit", "damage_bonus", "Light hit grants 1 stack (+3% Melee Damage/stack, max 8 = +24%, 7.5s)", 24, "%"),
        ("heavy_attack", "damage_bonus", "Heavy hit grants 2 stacks (+3% Melee Damage/stack, max 8 = +24%, 7.5s)", 24, "%"),
    ],
    27: [
        ("damage_taken", "toughness_replenish", "Dropping to ≤5 Feel No Pain stacks restores +50% Toughness (30s CD)", 50, "%"),
        ("damage_taken", "stagger_suppress", "Unleashes 2.5m staggering shockwave on ≤5 stacks (30s CD)", None, None),
    ],
    28: [
        ("stagger_push", "tdr", "Pushing ≥1 enemy restores 1 Feel No Pain stack", None, None),
        ("stagger_push", "toughness_replenish", "Restores 1 Feel No Pain stack (+3% Toughness Replenishment/stack)", None, None),
    ],
    29: [
        ("always_on", "toughness_replenish", "+2.5% Toughness Replenishment per Feel No Pain stack (up to +25%)", 25, "%"),
    ],
    30: [
        ("ranged_hit", "cooldown_reduction", "Lucky Bullet proc grants +100% Ability Cooldown Regen for 2.5s", 100, "%"),
    ],
    31: [
        ("ranged_hit", "crit_chance", "Lucky Bullet shot is a guaranteed Critical Hit", 100, "%"),
    ],
    32: [
        ("ranged_hit", "damage_bonus", "Lucky Bullet grants +15% Ranged Damage to you and Allies in Coherency (8s)", 15, "%"),
        ("ranged_hit", "team_utility", "Shares +15% Ranged Damage buff with Allies in Coherency on Lucky Bullet", None, None),
    ],
    33: [
        ("always_on", "tdr", "+10% Toughness Damage Reduction", 10, "%"),
    ],
    34: [
        ("damage_taken", "strength", "+2% Strength per stack when you/coherency ally takes damage (max 5 = +10%, 10s)", 10, "%"),
        ("damage_taken", "tdr", "At 5 stacks: +15% Toughness Damage Reduction", 15, "%"),
        ("coherency", "strength", "Also stacks when Allies in Coherency take damage", None, None),
    ],
    35: [
        ("combat_ability", "mobility_utility", "+20% Movement Speed for 6s to you and Allies in Coherency", 20, "%"),
        ("combat_ability", "immunities", "Stun & Suppression Immunity for 6s to you and Allies in Coherency", None, None),
        ("combat_ability", "team_utility", "Applies Move Speed & Stun/Suppression Immunity to Coherency Allies", None, None),
    ],
    36: [
        ("heavy_attack", "all_dr", "+15% All-Damage Reduction while winding up Melee attacks", 15, "%"),
    ],
    37: [
        ("heavy_attack", "immunities", "Uninterruptible while winding up Melee attacks", None, None),
        ("heavy_attack", "mobility_utility", "No movement speed penalty while winding up Melee attacks", None, None),
    ],
    38: [
        ("melee_kill", "crit_chance", "+2% Crit Chance per Kill for 12s (max 8 stacks = +16%)", 16, "%"),
        ("ranged_kill", "crit_chance", "+2% Crit Chance per Kill for 12s (max 8 stacks = +16%)", 16, "%"),
    ],
    39: [
        ("damage_taken", "damage_bonus", "+15% Damage for 5s on taking or blocking a Melee hit", 15, "%"),
        ("dodge", "damage_bonus", "+15% Damage for 5s on Successful Dodge", 15, "%"),
    ],
    40: [
        ("elite_special_kill", "rending", "+15% Rending for 10s on Elite Kill", 15, "%"),
    ],
    41: [
        ("reload_swap", "damage_bonus", "+15% Ranged Damage for 8s on Reload", 15, "%"),
    ],
    42: [
        ("always_on", "damage_bonus", "+27.5% Explosion Radius", 27.5, "%"),
    ],
    43: [
        ("combat_ability", "taunt", "Taunts enemies within 12m for 15s; repeats at 3s and 6s (50s CD)", None, None),
        ("combat_ability", "stagger_suppress", "Initial 12m shout staggers nearby enemies (repeat pulses taunt without stagger)", None, None),
    ],
    44: [
        ("combat_ability", "stagger_suppress", "24m Bull Rush charge knocks back and staggers enemies (25s CD)", None, None),
        ("combat_ability", "attack_speed", "+25% Attack Speed for 5s after Indomitable", 25, "%"),
        ("combat_ability", "mobility_utility", "+25% Movement Speed for 5s after Indomitable", 25, "%"),
    ],
    45: [
        ("combat_ability", "damage_bonus", "+15% Close Range Damage for 12s (60s CD)", 15, "%"),
        ("combat_ability", "attack_speed", "+25% Ranged Rate of Fire for 12s", 25, "%"),
        ("combat_ability", "ammo_reload", "Auto-reloads, +65% Reload Speed, returns 50% ammo consumed", 65, "%"),
        ("combat_ability", "mobility_utility", "-50% Braced Movement Speed penalty while active", None, None),
    ],
    46: [
        ("combat_ability", "toughness_replenish", "+10% Toughness replenished per enemy hit by Indomitable", 10, "%"),
    ],
    47: [
        ("combat_ability", "bleed", "Indomitable applies 5 Bleed stacks to each enemy hit", 5, "stacks"),
    ],
    48: [
        ("stagger_push", "cooldown_reduction", "Staggering with Melee/Push restores 1.5% Loyal Protector CD (0.1s ICD)", 1.5, "%"),
    ],
    49: [
        ("combat_ability", "damage_bonus", "+15% Ranged Damage during Point-Blank Barrage", 15, "%"),
        ("combat_ability", "rending", "+15% Ranged Rending during Point-Blank Barrage", 15, "%"),
    ],
    50: [
        ("combat_ability", "burn", "Ranged hits during Point-Blank Barrage apply 4 Burn stacks (max 16)", 4, "stacks"),
    ],
    51: [
        ("combat_ability", "damage_bonus", "Enemies Taunted by Loyal Protector take +20% Damage for 15s", 20, "%"),
    ],
    52: [
        ("stagger_push", "cleave_impact", "Empowered Push (+250% Push Impact in Lua; tooltip says +2.5%, 8s CD)", 250, "%"),
    ],
    53: [
        ("combat_ability", "toughness_replenish", "+2.5% Toughness per shot and +15% Toughness per reload during Barrage", 15, "%"),
    ],
    54: [
        ("blitz_grenade", "damage_bonus", "Single-target Rock throw (1200 base damage, 4 charges, 1/45s regen)", None, None),
        ("blitz_grenade", "stagger_suppress", "High single-target Stagger (staggers Monstrosities on Weakspot)", None, None),
    ],
    55: [
        ("block", "taunt", "Blocking Melee or Shield-blocking Ranged attacks Taunts attacker for 8s", None, None),
        ("stagger_push", "taunt", "Pushing enemies Taunts them for 8s", None, None),
    ],
    56: [
        ("combat_ability", "toughness_replenish", "10% instant Toughness per pulse + 0.5%/s per enemy hit (max 20 stacks, 3.25s)", 10, "%"),
    ],
    57: [
        ("combat_ability", "damage_bonus", "+2.5% Damage per enemy hit by Indomitable for 10s (max 20 = +50%)", 50, "%"),
    ],
    58: [
        ("blitz_grenade", "cooldown_reduction", "Replenishes 1 Rock charge on Weakspot hit or miss (5s CD)", 1, "flat"),
        ("weakspot", "cooldown_reduction", "Weakspot hit with Big Friendly Rock refunds 1 charge (5s CD)", None, None),
    ],
    59: [
        ("damage_taken", "strength", "Any ally Toughness break (map-wide) grants +10% Strength for 10s (20s CD)", 10, "%"),
        ("damage_taken", "tdr", "Any ally Toughness break (map-wide) grants +25% Toughness DR for 10s (20s CD)", 25, "%"),
        ("revive_assist", "team_utility", "Any ally downed (map-wide) grants +25% Revive Speed for 10s", 25, "%"),
        ("revive_assist", "immunities", "Any ally downed (map-wide) grants Stun Immunity for 10s", None, None),
    ],
    60: [
        ("always_on", "corruption_defense", "+40% Corruption Resistance", 40, "%"),
    ],
    61: [
        ("melee_hit", "all_dr", "+4% Melee Damage Resistance per melee sweep (max 5 stacks = ~18.5% DR)", 18.5, "%"),
    ],
    62: [
        ("stagger_push", "brittleness", "Pushing enemies applies 4 stacks of Brittleness (10% armor reduction, 5s)", 10, "%"),
    ],
    63: [
        ("ranged_hit", "burn", "Explosions apply 1 Burn stack (2 at epicenter, max 8 stacks)", 2, "stacks"),
    ],
    64: [
        ("block", "block_stamina", "Perfect Blocks can block all Melee Attacks including overheads", None, None),
        ("block", "damage_bonus", "+20% Melee Damage for 5s on Perfect Block", 20, "%"),
    ],
    65: [
        ("spend_stamina", "all_dr", "+12.5% All-Damage Resistance while above 75% Stamina", 12.5, "%"),
    ],
    66: [
        ("always_on", "crit_chance", "+75% Critical Strike Damage", 75, "%"),
    ],
    67: [
        ("melee_hit", "attack_speed", "+2.5% Melee Attack Speed per chained hit for 5s (max 5 = +12.5%)", 12.5, "%"),
    ],
    68: [
        ("heavy_attack", "damage_bonus", "+15% Melee Damage for 5s on Heavy Melee Hit", 15, "%"),
    ],
    69: [
        ("spend_stamina", "ammo_reload", "While bracing: -60% Sway, -20% Spread, -15% Recoil (drains 0.5 Stamina/s)", 20, "%"),
    ],
    70: [
        ("elite_special_kill", "all_dr", "+10% All-Damage Resistance for 5s on Elite or Specialist Kill", 10, "%"),
    ],
    71: [
        ("ranged_hit", "toughness_replenish", "Replenishes 12.5% Toughness/s while bracing or shooting a Ranged weapon", 12.5, "%"),
    ],
    72: [
        ("damage_taken", "all_dr", "+20% Ranged Damage Resistance for 2.5s on taking Ranged damage (4s CD)", 20, "%"),
    ],
    73: [
        ("ranged_kill", "attack_speed", "+1.5% Fire Rate per Burst Limiter Override stack (max 10 = +15%)", 15, "%"),
    ],
    74: [
        ("melee_kill", "ammo_reload", "+10% Lucky Bullet proc chance on next shot per Melee Kill swing (max 10 = +100%)", 100, "%"),
    ],
    75: [
        ("melee_hit", "tdr", "+1.25% Toughness DR per Heavy Hitter stack (max 8 = +10%)", 10, "%"),
    ],
    76: [
        ("melee_hit", "cleave_impact", "+12.5% Melee Cleave per Heavy Hitter stack (max 8 = +100%)", 100, "%"),
    ],
    77: [
        ("melee_kill", "toughness_replenish", "+15% Toughness from Melee Kills per Heavy Hitter stack (max 8 = +120%)", 120, "%"),
    ],
    78: [
        ("melee_hit", "cleave_impact", "+7.5% Melee Impact per Heavy Hitter stack (max 8 = +60%)", 60, "%"),
    ],
    79: [
        ("melee_hit", "attack_speed", "+10% Attack Speed while Heavy Hitter is at 8 stacks", 10, "%"),
    ],
    80: [
        ("always_on", "ammo_reload", "+35% Weapon Swap (Wield) Speed", 35, "%"),
    ],
    81: [
        ("blitz_grenade", "damage_bonus", "+3 extra cluster grenades from Bombs Away! (6 -> 9 total)", 3, "flat"),
    ],
    82: [
        ("reload_swap", "damage_bonus", "Emptying clip grants +15% Melee Damage for 6s", 15, "%"),
        ("reload_swap", "attack_speed", "Emptying clip grants +7.5% Melee Attack Speed for 6s", 7.5, "%"),
    ],
    83: [
        ("melee_kill", "damage_bonus", "+3% Ranged Damage on Melee Kill for 10s (max 5 stacks = +15%)", 15, "%"),
    ],
    84: [
        ("elite_special_kill", "cooldown_reduction", "+50% Ability Cooldown Regen for 4s when you/coherency ally kills an Elite", 50, "%"),
        ("coherency", "cooldown_reduction", "Triggers on Elite kills by Allies in Coherency", None, None),
    ],
    85: [
        ("always_on", "strength", "+10% Melee Weakspot Strength", 10, "%"),
    ],
    86: [
        ("ranged_hit", "all_dr", "+25% All-Damage Reduction while bracing or shooting a Ranged weapon", 25, "%"),
    ],
}

CODEX: dict[int, str] = {
    1: "`ogryn_multiple_enemy_heavy_hits_restore_toughness` (`on_sweep_finish`): requires `num_hit_units > 1`; restores `15%` Toughness on Heavy (`is_heavy` or `melee_attack_strength == \"heavy\"`) and `5%` on Light.",
    2: "`ogryn_heavy_hits_toughness` (`on_sweep_finish`): requires `num_hit_units == 1`; restores `15%` Toughness on Heavy and `5%` on Light.",
    3: "`ogryn_increased_coherency_regen`: passive `stat_buffs.toughness_regen_rate_modifier = +1.0` (+100% Coherency Toughness regen rate).",
    4: "`ogryn_reload_speed_on_empty`: conditional `stat_buffs.reload_speed = +0.2` when current slot clip is `0%` upon entering reload.",
    5: "`ogryn_hitting_multiple_with_melee_grants_melee_damage_bonus` (`on_sweep_finish`): stores `num_hit_units` (clamped `0..10`) to lerp `melee_damage` up to `+30%` on the next swing.",
    6: "`ogryn_better_ogryn_fighting`: passive `+30%` `damage_vs_ogryn` & `damage_vs_chaos_plague_ogryn`, plus `0.7` (`-30%`) incoming damage multiplier from both.",
    7: "`ogryn_melee_damage_coherency_improved` (Aura, `max_stacks = 1`): `+10%` `melee_damage` to self and Coherency allies.",
    8: "`ogryn_aura_increased_damage_vs_suppressed` (Aura, `+20%` `damage_vs_suppressed`) + personal `ogryn_suppression_increase` (`+25%` `suppression_dealt`).",
    9: "`ogryn_toughness_regen_aura` (Aura, `max_stacks = 1`): `+20%` `toughness_replenish_modifier` for self and Coherency allies.",
    10: "`ogryn_passive_stagger`: passive `+25%` `melee_impact_modifier` plus `on_hit`/`on_push_hit` stagger proc restoring `5%` Stamina (`cooldown_duration = 0.75s`).",
    11: "`ogryn_targets_recieve_damage_taken_increase_debuff` (`on_melee_hit`, damaging non-kill): applies `ogryn_recieve_damage_taken_increase_debuff` (`damage_taken_modifier = +0.15`, `5s`, `max_stacks = 1`).",
    12: "`ogryn_grenade_box_cluster` (`max_charges = 3`): high-impact single-target box that splits into `6` cluster grenades on enemy hit.",
    13: "`ogryn_grenade_frag` (`max_charges = 1`): massive `16m` radius Frag Bomb with `2s` fuse.",
    14: "`ogryn_increased_toughness_at_low_health`: conditional `+100%` `toughness_replenish_modifier` while `current_health_percent < 0.5`.",
    15: "`ogryn_heavy_attacks_bleed` (`on_melee_hit`, damaging non-kill): applies `4` stacks of `bleed` on Heavy hits or `1` stack on Light hits.",
    16: "`ogryn_staggering_increases_damage_taken` (`on_hit` melee stagger or `on_push_hit`): applies `ogryn_staggering_damage_taken_increase` (`+15%` melee damage taken, `5s`).",
    17: "`ogryn_movement_speed_on_ranged_kill`: `on_ranged_kill` grants `+20%` `movement_speed` for `3s`.",
    18: "`ogryn_increased_ammo_reserve_passive`: passive `+25%` `ammo_reserve_capacity`.",
    19: "`ogryn_increased_reload_speed_on_multiple_hits` (`on_hit`): tracks distinct `attacked_unit`s hit within `multi_hit_window = 0.5s`; hitting `>= 3` grants `ogryn_increased_reload_speed_on_multiple_hits_effect` (`+15%` reload speed until next reload completes).",
    20: "`ogryn_passive_ammo_replenishment` (`interval_buff`, `interval = 15s`): server-side `Ammo.add_to_all_slots(unit, 0.01)` (+1% reserve ammo every 15s).",
    21: "Special rule `ogryn_no_ammo_consumption_passive` (`15%` Lucky Bullet chance) + `ogryn_blo_new_passive` (`on_ranged_kill` -> `ogryn_blo_stacking_buff`: `+2%` `ranged_damage`/stack, `max_stacks = 10`, `10s`; writes module-level `blo_passive_lerp_value`).",
    22: "`ogryn_reduce_damage_taken_on_disabled_allies`: lerps `damage_taken_multiplier` by `+20%` per incapacitated ally within `20m` (up to `3` allies / `60%`).",
    23: "`ogryn_carapace_armor_parent` (`restore_child_duration = 2s`, `start_at_max = true`) + `ogryn_carapace_armor_child` (`max_stacks = 10`): `+3%` `toughness_replenish_modifier` and `0.97` `toughness_damage_taken_multiplier` per stack; `on_player_hit_received` removes 1 stack (`1s` ICD).",
    24: "`ogryn_windup_increases_power_parent` (`on_windup_trigger` / auto-complete `on_sweep_start`): stacks `ogryn_windup_increases_power_child` up to `4` (`+7.5%` damage & `+7.5%` impact per stack = `+30%` max).",
    25: "`ogryn_reduce_damage_taken_per_bleed`: broadphase scans nearby enemies with `buff_keywords.bleeding` to lerp `damage_taken_multiplier` up to `6` stacks (`-30%`).",
    26: "`ogryn_passive_heavy_hitter` (`on_melee_hit`, `target_number == 1`, non-push): adds `1` (Light) or `2` (Heavy) stacks of `ogryn_heavy_hitter_damage_effect` (`+3%` `melee_damage`/stack, `max_stacks = 8`, `7.5s`).",
    27: "`ogryn_carapace_armor_explosion_on_zero_stacks_effect` (`duration = 30s` cooldown): at `<= 5` Feel No Pain stacks, replenishes `50%` Toughness and triggers `ogryn_carapace_armor_explosion` (`2.5m` stagger).",
    28: "Special rule `ogryn_carapace_armor_add_stack_on_push`: `on_push_finish` with `num_hit_units > 0` restores `1` Feel No Pain stack.",
    29: "Special rule `ogryn_carapace_armor_more_toughness`: enables `conditional_stat_buffs` (`+2.5%` `toughness_replenish_modifier`/stack) on `ogryn_carapace_armor_child`.",
    30: "`ogryn_passive_proc_combat_ability_cooldown_reduction` (`on_ammo_consumed` with `is_leadbelcher_shot`): grants `ogryn_no_ammo_consumption_passive_cooldown_buff` (`+100%` CDR for `2.5s`).",
    31: "Special rule `ogryn_leadbelcher_auto_crit`: shots triggering Lucky Bullet are guaranteed Critical Strikes.",
    32: "`ogryn_blo_ally_ranged_buffs` (`on_ammo_consumed` with `is_leadbelcher_shot`): applies `ogryn_blo_ally_ranged_buff` (`+15%` Ranged Damage, `8s`) to all units in Coherency.",
    33: "`player_toughness_damage_reduction_node_buff_medium_1`: passive `+10%` Toughness Damage Reduction (`toughness_damage_taken_modifier`).",
    34: "`ogryn_damage_taken_by_all_increases_strength_tdr` (`on_damage_taken` to self or Coherency ally, no ICD): stacks `+2%` `power_level_modifier` (`max_stacks = 5`, `10s`) and grants `+15%` TDR (`0.85` multiplier) at `5` stacks.",
    35: "`ogryn_charge_grants_allied_movement_speed` (`on_combat_ability`): grants `ogryn_allied_movement_speed_buff` (`+20%` move speed + stun/suppression immunity for `6s`) to self and Coherency allies.",
    36: "`ogryn_windup_reduces_damage_taken`: conditional `damage_taken_multiplier = 0.85` (`15%` DR) while `Action.is_current_action_windup` is true.",
    37: "`ogryn_windup_is_uninterruptible`: conditional `buff_keywords.uninterruptible` and `weapon_action_movespeed_reduction_multiplier = 0` while winding up melee attacks.",
    38: "`ogryn_crit_chance_on_kill` (`on_kill`): grants `ogryn_crit_chance_on_kill_effect` (`+2%` crit chance, `max_stacks = 8`, `12s`).",
    39: "`ogryn_melee_revenge_damage` (`on_player_hit_received` / `on_successful_dodge`, gated by `CheckProcFunctions.on_melee_hit`): grants `ogryn_melee_revenge_damage_buff` (`+15%` Damage for `5s`) on taking/blocking melee hits or melee-typed dodges.",
    40: "`ogryn_rending_on_elite_kills` (`on_elite_kill`, `allow_proc_while_active = true`): `+15%` `rending_multiplier` for `10s`.",
    41: "`ogryn_increased_damage_after_reload` (`on_reload`, `allow_proc_while_active = true`): `+15%` `ranged_damage` for `8s`.",
    42: "`ogryn_increase_explosion_radius`: passive `+27.5%` `explosion_radius_modifier`.",
    43: "`ogryn_taunt_shout` (`cooldown = 50s`): initial `12m` staggering shout applies `taunted` (`15s`), followed by `ogryn_repeat_taunt` (`ogryn_shout_no_stagger`) pulses at `3s` and `6s`.",
    44: "`ogryn_charge_increased_distance` (`cooldown = 25s`): `24m` Bull Rush stagger charge granting `+25%` Attack Speed & `+25%` Move Speed for `5s`.",
    45: "`ogryn_ranged_stance` (`cooldown = 60s`, `duration = 12s`): auto-reloads, `+25%` `ranged_attack_speed`, `+65%` `reload_speed`, `+15%` close-range damage, `-50%` braced move penalty, returns `50%` ammo spent (including Lucky Bullet `saved_ammo`).",
    46: "`ogryn_bull_rush_hits_replenish_toughness` (`on_hit` with `damage_types.ogryn_lunge` while lunging): restores `10%` Toughness per enemy hit.",
    47: "`ogryn_charge_bleed` (`on_hit` with `damage_types.ogryn_lunge`, once per enemy per lunge): applies `5` stacks of `bleed`.",
    48: "`ogryn_taunt_staggers_reduce_cooldown` (`on_stagger_hit` with `melee` or `push`, `0.1s` ICD): restores `1.5%` `combat_ability` cooldown.",
    49: "`ogryn_ranged_stance_armor_pierce` (`duration = 12s`): `+15%` `ranged_damage` and `+15%` `ranged_rending_multiplier` during Point-Blank Barrage.",
    50: "Special rule `ogryn_ranged_stance_fire_shots`: Ranged hits during Point-Blank Barrage apply `4` stacks of `burn` (max `16`).",
    51: "`ogryn_taunt_increased_damage_taken_buff` (`duration = 15s`, `max_stacks = 1`): `stat_buffs.damage_taken_multiplier = 1.2` (+20% damage taken) on enemies hit by Loyal Protector.",
    52: "`ogryn_empowered_push` (`cooldown_duration = 8s`, `on_push_finish`): `conditional_stat_buffs.push_impact_modifier = 2.5` (+250% push impact) when off cooldown.",
    53: "Special rule `ogryn_ranged_stance_toughness_regen`: during Point-Blank Barrage, restores `+2.5%` Toughness per shot and `+15%` per reload.",
    54: "`ogryn_grenade_friend_rock` (`max_charges = 4`, `resource_cost_per_charge = 45s`) + `ogryn_friend_grenade_replenishment` passive recharge; disables grenade pickups.",
    55: "`ogryn_blocking_ranged_taunts` (`on_block` / `on_push_hit`): applies `taunted_short` (`8s`) to non-monster attackers/pushed enemies if not already taunted.",
    56: "`ogryn_taunt_restore_toughness` (`on_ogryn_shout`): restores `10%` Toughness immediately and adds up to `20` stacks of `ogryn_taunt_restore_toughness_over_time` (`0.5%`/s per stack, `3.25s`).",
    57: "`ogryn_charge_trample` (`on_hit` with `damage_types.ogryn_lunge`): stacks `ogryn_charge_trample_buff` (`+2.5%` `damage`, `max_stacks = 20`, `10s`).",
    58: "`ogryn_replenish_rock_on_miss` (`on_player_projectile_finished`, `cooldown_duration = 5s`): restores `1` grenade charge if `ogryn_grenade_friend_rock` misses or hits a weakspot.",
    59: "`ogryn_protect_allies_toughness_broken` (`+10%` Strength, `+25%` TDR for `10s`, `20s` CD on any teammate Toughness break map-wide) + `ogryn_protect_allies` (`+25%` Revive Speed & `stun_immune` for `10s` on any teammate downed map-wide).",
    60: "`ogryn_corruption_resistance`: passive `corruption_taken_multiplier = 0.6` (+40% Corruption Resistance).",
    61: "`ogryn_melee_attacks_give_mtdr` (`on_sweep_finish`, `num_hit_units > 0`): stacks `ogryn_melee_attacks_give_mtdr_stacking_buff` (`melee_damage_taken_multiplier = 0.96`, `max_stacks = 5`, no timer; a single unblocked melee hit wipes all stacks).",
    62: "`ogryn_pushing_applies_brittleness` (`on_push_hit`): applies `4` stacks of `rending_debuff` (`10%` Brittleness, `5s`).",
    63: "`ogryn_explosions_burn` (`on_explosion_hit`, damaging non-kill, excludes `powermaul_explosion`): applies `1` Burn stack (`2` on `close_explosion_hit`), capped at `8` stacks (refreshes duration if >= 8).",
    64: "`ogryn_block_all_attacks_perfect`: grants `buff_keywords.block_unblockable` during `is_perfect_blocking` and triggers `ogryn_block_all_attacks_perfect_damage_boost` (`+20%` Melee Damage, `5s` max, consumed on first `on_sweep_finish`).",
    65: "`ogryn_damage_reduction_on_high_stamina`: conditional `damage_taken_multiplier = 0.875` (+12.5% DR) while `stamina.current_fraction > 0.75`.",
    66: "`ogryn_crit_damage_increase`: passive `+75%` `critical_strike_damage`.",
    67: "`ogryn_stacking_attack_speed` (`on_sweep_finish`): increments `chained` on hit (`0` on whiff); when `chained > 1`, stacks `ogryn_stacking_attack_speed_active_buff` (`+2.5%` melee attack speed, `max_stacks = 5`, `5s`).",
    68: "`ogryn_melee_damage_after_heavy` (`on_sweep_finish`, `is_heavy` and `num_hit_units > 0`): `+15%` `melee_damage` for `5s`.",
    69: "`ogryn_drain_stamina_for_handling`: while bracing with Stamina (`0.5`/s drain), grants `sway_modifier = 0.4` (`-60%`), `spread_modifier = -0.2`, `recoil_modifier = -0.15`.",
    70: "`ogryn_damage_reduction_after_elite_kill` (`on_elite_or_special_kill`): `damage_taken_multiplier = 0.9` (+10% DR) for `5s`.",
    71: "`ogryn_regen_toughness_on_braced`: replenishes `12.5%` Toughness/s while bracing or shooting (including `0.5s` grace after `shooting_end_time`).",
    72: "`ogryn_ranged_damage_immunity` (`on_damage_taken` ranged, `4s` CD): `ranged_damage_taken_multiplier = 0.8` (+20% Ranged DR) for `2.5s`.",
    73: "`ogryn_blo_fire_rate`: lerps `ranged_attack_speed` up to `+15%` (`+1.5%` x `10` Burst Limiter Override stacks via module-level `blo_passive_lerp_value`).",
    74: "`ogryn_blo_melee` (`on_melee_kill`, once per sweep): stacks `ogryn_blo_melee_active_buff` (`+10%` `leadbelcher_chance_bonus` per stack, `max_stacks = 10`, no expiry; all stacks consumed on next `on_ammo_consumed`).",
    75: "`ogryn_heavy_hitter_tdr`: lerps `toughness_damage_taken_multiplier` from `1.0` to `0.90` (`+1.25%` TDR x `8` Heavy Hitter stacks).",
    76: "`ogryn_heavy_hitter_cleave`: lerps `max_melee_hit_mass_attack_modifier` up to `+100%` (`+12.5%` x `8` Heavy Hitter stacks).",
    77: "Special rule `ogryn_heavy_hitter_max_stacks_improves_toughness`: adds `ogryn_heavy_hitter_max_stacks_improves_toughness` (`+15%` melee-kill Toughness per Heavy Hitter stack, up to `+120%`).",
    78: "`ogryn_heavy_hitter_stagger`: lerps `melee_impact_modifier` up to `+60%` (`+7.5%` x `8` Heavy Hitter stacks).",
    79: "`ogryn_heavy_hitter_attack_speed_effect`: grants `+10%` generic `attack_speed` (Melee & Ranged) while `heavy_hitter_lerp_value >= 1` (8 stacks).",
    80: "`ogryn_wield_speed_increase`: passive `+35%` `wield_speed` (faster weapon/item swap).",
    81: "`ogryn_big_box_of_hurt_more_bombs`: passive `+3` `ogryn_grenade_box_cluster_amount` (6 -> 9 grenades).",
    82: "`ogryn_ranged_improves_melee` (`on_ammo_consumed` when clip reaches `0%`): `+15%` `melee_damage` and `+7.5%` `melee_attack_speed` for `6s`.",
    83: "`ogryn_melee_improves_ranged` (`on_melee_kill`): stacks `ogryn_melee_improves_ranged_stacking_buff` (`+3%` `ranged_damage`, `max_stacks = 5`, `10s`).",
    84: "`ogryn_cooldown_on_elite_kills_by_coherence` (`on_minion_death`, `breed.tags.elite` by unit in Coherency): grants `ogryn_cooldown_on_elite_kills_buff` (`+50%` CDR for `4s`).",
    85: "`ogryn_weakspot_damage`: passive `+10%` `melee_weakspot_power_modifier`.",
    86: "`ogryn_bracing_reduces_damage_taken`: conditional `damage_taken_multiplier = 0.75` (+25% DR) while bracing or shooting (including `0.5s` grace after `shooting_end_time`).",
}

ALERTS: dict[int, list[dict[str, str]]] = {
    10: [
        {
            "level": "hidden",
            "text": "`ogryn_passive_stagger` subscribes to `on_push_hit` in addition to `on_hit` and accepts `params.attack_type == nil`, so staggering enemies with a Push also restores 5% Stamina (0.75s ICD) despite the tooltip specifying Melee Attacks.",
        },
    ],
    16: [
        {
            "level": "hidden",
            "text": "`ogryn_staggering_increases_damage_taken` also procs on staggering Pushes (`on_push_hit`), and applies `melee_damage_taken_modifier = +0.15` directly to the enemy — boosting Melee Damage dealt by all allies, not just you.",
        },
    ],
    19: [
        {
            "level": "hidden",
            "text": "Pacemaker (`ogryn_increased_reload_speed_on_multiple_hits`) does not require a single attack: it counts 3 distinct enemies hit across any `on_hit` events within a rolling `0.5s` window (`multi_hit_window = 0.5`), but ignores `on_push_hit`.",
        },
    ],
    20: [
        {
            "level": "note",
            "text": "Internal talent ID is still `ogryn_free_reload_after_ability`, but Patch 1.14.1 Lua runs `ogryn_passive_ammo_replenishment` (`interval_buff`: +1% reserve ammo every 15s).",
        },
    ],
    21: [
        {
            "level": "bug",
            "text": "`ogryn_blo_stacking_buff` writes stack progress into a file-level module local `blo_passive_lerp_value` in `ogryn_buff_templates.lua` (and zeroes it on expiry) instead of per-unit state — multiple BLO Ogryns in one mission overwrite each other's `Heat of Battle` scaling.",
        },
    ],
    23: [
        {
            "level": "hidden",
            "text": "Feel No Pain (`ogryn_carapace_armor_child`) applies `toughness_damage_taken_multiplier = 0.97` per stack (`1 - 0.97^10 = 26.26%` multiplicative Toughness DR only, zero Health DR), has a hidden 1s stack-loss ICD, and ignores blocked, 0-damage, and `imperium` friendly-fire hits.",
        },
    ],
    25: [
        {
            "level": "hidden",
            "text": "`ogryn_reduce_damage_taken_per_bleed` polls `DamageSettings.in_melee_range` (8m) once every `1.0s` for `buff_keywords.bleeding` from any player/companion source, so DR counts allied Bleeds and lingers up to `1.0s` after targets die.",
        },
    ],
    26: [
        {
            "level": "bug",
            "text": "`ogryn_passive_heavy_hitter` writes stack progress into a shared module-level local `heavy_hitter_lerp_value` in `ogryn_buff_templates.lua`; if 2+ Ogryns run Heavy Hitter, they overwrite each other's subnode scaling and strip `Just Getting Started` whenever another Ogryn is <8 stacks.",
        },
        {
            "level": "hidden",
            "text": "Stack generation only checks `params.target_number <= 1`: if the very first enemy contacted in a swing is an impervious shield (`damage_efficiency == nil` or `\"push\"`), subsequent enemies hit in the same cleave do not grant Heavy Hitter stacks.",
        },
    ],
    27: [
        {
            "level": "hidden",
            "text": "Triggers at `<= 5` Feel No Pain stacks (`ogryn_carapace_explosion.stacks = 5`) despite internal ID `on_zero_stacks`; if the triggering hit downs you, the 2.5m stagger blast still detonates while the +50% Toughness restore is skipped.",
        },
    ],
    30: [
        {
            "level": "hidden",
            "text": "`ogryn_no_ammo_consumption_passive_cooldown_buff` restores `1.0s` cooldown on discrete `1.0s` ticks (`t > fixed_t + 1`) over a `2.5s` duration, so an unrefreshed single Lucky Bullet proc only refunds `2.0s` of cooldown instead of `2.5s`.",
        },
    ],
    34: [
        {
            "level": "hidden",
            "text": "`ogryn_damage_taken_by_all_increases_strength_tdr` has no internal cooldown on `on_damage_taken`, so rapid Toughness chip damage on you or any Coherency ally instantly builds and maintains all 5 stacks.",
        },
    ],
    39: [
        {
            "level": "hidden",
            "text": "`ogryn_melee_revenge_damage` applies `CheckProcFunctions.on_melee_hit` to the entire template: taking Ranged hits never procs it, blocking a Melee hit (`damage_absorbed > 0`) does proc it, and `on_successful_dodge` requires a melee-typed attack.",
        },
    ],
    43: [
        {
            "level": "hidden",
            "text": "The repeat pulses at `3s` and `6s` run `ogryn_shout_no_stagger` — they re-apply the 15s Taunt and trigger `No Pain!` (`on_ogryn_shout`), but only the initial activation staggers enemies.",
        },
    ],
    45: [
        {
            "level": "hidden",
            "text": "`ogryn_ranged_stance` counts `params.saved_ammo` toward `ammo_spent`, meaning free shots from `Burst Limiter Override` (Lucky Bullet) still refund 50% ammo to your reserve when Point-Blank Barrage ends.",
        },
    ],
    48: [
        {
            "level": "hidden",
            "text": "Go again! (`ogryn_taunt_staggers_reduce_cooldown`) has a hidden 0.1s internal cooldown (`next_proc_t = t + 0.1`) and only triggers on `melee` or `push` staggers (ranged/explosion staggers do not count).",
        },
    ],
    50: [
        {
            "level": "hidden",
            "text": "`ogryn_ranged_stance_fire_shots` deduplicates targets via `fire_targets_hit` (cleared on `on_shoot`), so multi-pellet shotgun blasts (Kickback / Ripper Gun) apply 4 Burn stacks once per target per shot rather than per pellet.",
        },
    ],
    52: [
        {
            "level": "bug",
            "text": "Tooltip formats `push_impact_modifier = 2.5` as `+2.5%`, but Lua applies `+250%` Push Impact (`stat_buffs.push_impact_modifier = 2.5`) on an 8s cooldown.",
        },
    ],
    53: [
        {
            "level": "hidden",
            "text": "Bullet Bravado (`ogryn_ranged_stance_toughness_regen`) triggers `+2.5%` Toughness on `on_shoot` / `on_shoot_projectile` for every shot fired — even if the shot misses completely.",
        },
    ],
    56: [
        {
            "level": "hidden",
            "text": "Because Loyal Protector emits `on_ogryn_shout` on all 3 pulses (`0s`, `3s`, `6s`), `No Pain!` guarantees `3 x 10% = 30%` instant Toughness even with 0 enemies hit, while its `3.25s` HoT duration bridges the `3.0s` pulse gap.",
        },
    ],
    59: [
        {
            "level": "hidden",
            "text": "Neither `ogryn_protect_allies_toughness_broken` (20s CD) nor `ogryn_protect_allies` (no CD) checks Coherency or distance — any teammate getting Toughness-broken or downed anywhere on the map triggers your buffs.",
        },
    ],
    61: [
        {
            "level": "hidden",
            "text": "`ogryn_melee_attacks_give_mtdr_stacking_buff` has no expiry timer (`0.96^5 = 18.46%` multiplicative Melee DR), but `on_damage_taken` (`on_melee_hit`) sets `template_data.finish = true` — wiping all 5 stacks at once on a single unblocked Melee hit.",
        },
    ],
    63: [
        {
            "level": "hidden",
            "text": "`ogryn_explosions_burn_blacklist` explicitly excludes `powermaul_explosion` (Power Maul energized melee blasts), so only grenade/projectile/barrel/ability explosions apply Burn stacks.",
        },
    ],
    64: [
        {
            "level": "hidden",
            "text": "Tooltip states `+20% Melee Damage for 5 seconds`, but `ogryn_block_all_attacks_perfect_damage_boost` exits immediately on `on_sweep_finish` — consumed by your very first melee swing after a Perfect Block, even if that swing misses.",
        },
    ],
    67: [
        {
            "level": "hidden",
            "text": "`ogryn_stacking_attack_speed` requires `chained > 1` (first hit swing grants 0 stacks; stacks 1–5 build on swings 2–6), and whiffing a single swing (`num_hit_units == 0`) immediately wipes all stacks.",
        },
    ],
    68: [
        {
            "level": "hidden",
            "text": "`ogryn_melee_damage_after_heavy` checks `params.is_heavy` without `params.melee_attack_strength == \"heavy\"`, so ranged weapon melee specials (Rumbler, Kickback, Stubber, Gauntlet bash) fail to proc it unlike `The Best Defence` and `Smash 'Em!`.",
        },
    ],
    69: [
        {
            "level": "note",
            "text": "`ogryn_drain_stamina_for_handling` declares `critical_strike_chance` in `conditional_stat_buffs`, but `talent_settings_shared` leaves it `nil` — only Sway (-60%), Spread (-20%), and Recoil (-15%) apply.",
        },
    ],
    71: [
        {
            "level": "hidden",
            "text": "`ogryn_regen_toughness_on_braced` stays active for a `0.5s` grace window after firing (`t <= shooting_end_time + 0.5`), regenerating ~6.25% Toughness per unbraced single shot and continuing to tick even if you quick-swap to melee.",
        },
    ],
    73: [
        {
            "level": "note",
            "text": "Internal talent ID is `ogryn_blo_wield_speed` (with an unused Wield Speed template left in Lua), but `ogryn_talents.lua` attaches `ogryn_blo_fire_rate` (+1.5% Fire Rate/stack only); inherits the shared `blo_passive_lerp_value` multi-Ogryn bug.",
        },
    ],
    74: [
        {
            "level": "hidden",
            "text": "`ogryn_blo_melee_active_buff` stacks never expire over time, and your next ammo-consuming shot consumes all accumulated stacks at once (`>= 9` stacks + 15% base guarantees Lucky Bullet).",
        },
    ],
    84: [
        {
            "level": "hidden",
            "text": "`ogryn_cooldown_on_elite_kills_buff` ticks `+0.5s` cooldown on discrete `1.0s` intervals (`t > fixed_t + 1`) over `4.0s`, so an unrefreshed single proc typically lands 3 ticks (`1.5s` refunded instead of `2.0s`).",
        },
    ],
    86: [
        {
            "level": "hidden",
            "text": "`ogryn_bracing_reduces_damage_taken` shares the `0.5s` post-shot grace window (`t <= shooting_end_time + 0.5`), granting +25% All-Damage Reduction for 0.5s after every unbraced ranged shot.",
        },
    ],
}

PRESETS = [
    {
        "id": "skullbreaker-heavy-hitter",
        "name": "Skullbreaker (Heavy Hitter)",
        "tagline": "30/30 Heavy-Melee Bleed Bruiser · Indomitable + Trample + Pulverise · Bonebreaker's Aura · 8-Stack Heavy Hitter + Crunch! + Delight in Destruction",
        "keystone": "Heavy Hitter",
        "pickedIds": [
            11, 5, 1, 2, 6,
            54, 58,
            33, 61, 65, 70,
            44, 46, 47, 57,
            85, 15, 68, 10,
            7,
            67, 24, 25, 36, 37, 40,
            26, 75, 79, 76,
        ],
    },
    {
        "id": "bulwark-feel-no-pain",
        "name": "Loyal Bulwark (Feel No Pain)",
        "tagline": "30/30 Havoc Frontline Tank · Loyal Protector + No Pain! + Valuable Distraction · Stay Close! · 10-Stack Feel No Pain + Attention Seeker",
        "keystone": "Feel No Pain",
        "pickedIds": [
            11, 1, 2, 39, 6,
            13,
            33, 61, 65, 60, 70, 72,
            43, 56, 51,
            10, 62, 59, 85, 15,
            9,
            84, 55, 52, 16, 34,
            23, 27, 28, 29,
        ],
    },
    {
        "id": "gunlugger-burst-limiter",
        "name": "Gunlugger (Burst Limiter Override)",
        "tagline": "30/30 Heavy Weapons Support · Point-Blank Barrage + Bullet Bravado + Light 'em Up · Bombs Away! · 10-Stack Burst Limiter Override + Good Shootin'",
        "keystone": "Burst Limiter Override",
        "pickedIds": [
            71, 39, 4, 6,
            12, 81,
            33, 86, 60, 72,
            45, 53, 50,
            18, 63, 69,
            8,
            41, 84, 80, 19, 20, 42, 17, 38, 66,
            21, 30, 31, 73,
        ],
    },
]
