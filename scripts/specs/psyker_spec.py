"""
Sanctuary Vault — Psyker (`psyker`, 82 nodes) Class Spec.

Compiled by `scripts/compile_class_vault.py psyker` into `src/data/psyker_vault.json`.
"""
from __future__ import annotations

META = {
    "displayName": "Psyker",
    "patch": "1.14.1",
    "layoutMode": "columns",
    "baseStats": {
        "health": 150,
        "toughness": 75,
        "stamina": 1,
        "critChance": 10,
        "wounds": 3,
    },
    "branchLabels": [
        {"label": "WARP SIPHON", "x": 680, "y": 1945},
        {"label": "EMPOWERED PSIONICS", "x": 1055, "y": 1945},
        {"label": "DISRUPT DESTINY", "x": 1400, "y": 1945},
    ],
}

# 4 genuinely distinct Psyker mechanics not in SHARED_KEYWORDS
EXTRA_KEYWORDS = {
    "warp_attack": (
        "active_trigger",
        "Warp Attack / Kill",
        "Aetheric Chrome",
        "#7C5CFF",
        "Attacks or kills dealt by Warp-typed damage (Force Staffs, Force Sword specials, Blitzes, Soulblaze).",
    ),
    "peril_state": (
        "reactive_trigger",
        "Peril / Quell / Warp Charge",
        "Pastel Violet Gloss",
        "#C8A6F8",
        "Generating, quelling, or holding Peril (Warp Charge %) or Warp Siphon charges.",
    ),
    "soulblaze": (
        "active_effect",
        "Soulblaze",
        "Neon Warp Azure",
        "#29B6FF",
        "Warpfire DoT stacks applied to enemies (ticks every 0.75s, up to 31 stacks; counts as Warp damage).",
    ),
    "peril_control": (
        "reactive_effect",
        "Peril Quell / Cost Reduction",
        "Candy Astral Violet",
        "#9B5DE5",
        "Instant Peril quelling, Peril generation reduction, active quell speed, or Overload protection.",
    ),
}

EXTRA_EFFECT_FEEDS_TRIGGER = {
    "soulblaze": ["target_burning", "warp_attack"],
    "peril_control": ["peril_state"],
}

EXTRA_KEYWORD_CAVEATS = {
    "soulblaze": [
        "Soulblaze (warpfire) caps at 31 stacks per enemy and ticks every 0.75s with low Carapace armor scaling.",
    ],
    "peril_control": [
        "Quelling and Peril generation both trigger Quietude and help sustain high-Peril scaling buffs without overloading.",
    ],
}

AUTO_ACCEPT_SUGGESTED_STATS = False

NAME_OVERRIDES = {
    8: "Kinetic Flayer",
    11: "Ethereal Shards",
    14: "Kinetic Resonance",
    18: "Becalming Eruption",
    19: "Warp Rupture",
    20: "Creeping Flames",
    21: "Precognition",
    22: "Warp Speed",
    23: "Quick Shards",
    26: "Psykinetic's Aura",
    27: "Mind in Motion",
    29: "Reality Anchor",
    30: "Enfeeble",
    40: "Bolstered Shield",
    41: "Sanctuary",
    42: "Telekine Dome",
    43: "Enervating Threshold",
    44: "Toughness Boost",
    48: "Inner Tranquility",
    49: "Essence Harvest",
    50: "Bio-Lodestone",
    51: "Psychic Leeching",
    52: "Overpowering Souls",
    53: "Perfectionism",
    54: "Purloin Providence",
    55: "Lingering Influence",
    56: "Charged Up",
    57: "In Fire Reborn",
    58: "Psychic Vampire",
    59: "Warp Battery",
    60: "Cruel Fortune",
    61: "Toughness Boost",
    62: "Toughness Damage Reduction",
    63: "Warp Unbound",
    69: "Focused Warp",
    70: "Peril Equilibrium",
    72: "Charged Strike",
    81: "Psykinetic's Grip",
}

DESC_OVERRIDES = {
    2: "• 4% Toughness replenishes for each 10% of Peril Quelled or Generated (40% Toughness per 100% Peril).",
    3: (
        "• 5% Toughness restored per second on Melee Weakspot Kills, up to 15% Toughness over 3 seconds.\n"
        "• 2.5% Toughness restores instantly on successful Melee Attacks (procs once per swing)."
    ),
    8: (
        "Attacks vs Specials, Elites, and Monstrosities have a 100% chance on Hit to trigger Brain Rupture.\n"
        "• Cooldown: 12 seconds."
    ),
    9: (
        "Charge up your psychic power and release it to deal immense Damage to a Single Enemy.\n"
        "• An augmented version of Brain Burst that deals +150% Damage.\n"
        "• Effective against Flak and Carapace; always targets Weakspots; cannot Critically Hit.\n"
        "• Casting at 97% Peril or higher triggers a self-explosion."
    ),
    11: "• Assail projectiles pierce through additional targets (+50% max hit mass for attack and impact).",
    12: (
        "Unleash a torrent of chain bio-lightning that arcs between enemies, dealing Electrocuting Damage over time and inflicting high Stagger. The secondary charged attack deals increased Damage and jumps faster.\n"
        "• Max range: 16 meters. Only targets torso hitzone; cannot Critically Hit; low Damage vs Carapace.\n"
        "• Cannot Stagger Monstrosities or enemies with an active Void shield.\n"
        "• Forces a brief Quelling action upon reaching 100% Peril (~8.5% Peril quelled); releasing below 100% Peril pushes enemies back."
    ),
    14: (
        "Using your Combat Ability buffs Brain Rupture for 10 seconds:\n"
        "• +75% Charge Speed.\n"
        "• -50% Peril Generation."
    ),
    15: (
        "• +10% Ability Cooldown Reduction for you and Allies in Coherency.\n"
        "• Does not stack with the same Aura from another Psyker."
    ),
    16: (
        "Quells 50% Peril while releasing a cone-shaped shout that Staggers enemies in front of you.\n"
        "• Base Cooldown: 30 seconds.\n"
        "• Can be used to prevent exploding from Perils of the Warp.\n"
        "• Warp wave travels through walls up to 30m and stuns enemies within 5m in front."
    ),
    17: (
        "Enter Scrier's Gaze, Quelling 50% Peril and gaining while overcharging:\n"
        "• +10% Damage, +20% Critical Chance, +10% Weakspot Damage, +20% Toughness Damage Reduction, 2.5% Toughness/s, and Suppression Immunity.\n"
        "• Gain +1% Damage per second in Scrier's Gaze (up to +30%), lingering for 10 seconds after overcharging ends.\n"
        "• Builds Peril while active (slowed by kills); ends at 100% Peril. Base Cooldown: 25 seconds (cooldown pauses while overcharging)."
    ),
    18: (
        "• -1% Peril Generation for each Enemy hit by Venting Shriek.\n"
        "• Stacks up to 25 times (-25% Peril Generation) for 5 seconds."
    ),
    19: (
        "Venting Shriek applies a debuff to hit enemies for 8 seconds:\n"
        "• -10% Damage Dealt.\n"
        "• +10% Damage Taken."
    ),
    20: (
        "Venting Shriek applies 1 to 6 Stacks of Soulblaze to hit targets based on your current Peril (up to 6 stacks at ~83%+ Peril).\n"
        "• Lasts 8 seconds, ticking every 0.75 seconds."
    ),
    21: (
        "Weakspot Kills grant 1 additional Stack while overcharging in Scrier's Gaze.\n"
        "• Each second spent in Scrier's Gaze also grants +1% Finesse Damage (up to +30%), lingering for 10 seconds after leaving Scrier's Gaze."
    ),
    22: (
        "While overcharging in Scrier's Gaze:\n"
        "• +20% Movement Speed.\n"
        "• Does not linger after the overcharging phase ends."
    ),
    23: "• +30% Assail charge replenish speed (reduces recharge time from 3s to 2.31s per shard).",
    26: (
        "• +50% Combat Ability Cooldown Regeneration (+0.5s restored per second) for 3 seconds when you kill an Elite or Specialist."
    ),
    27: (
        "• +5% Movement Speed.\n"
        "• Your Movement Speed is not reduced while Quelling Peril or Reloading."
    ),
    29: (
        "While overcharging in Scrier's Gaze:\n"
        "• -20% Peril Generated.\n"
        "• +70% Active Quelling Speed.\n"
        "• Does not linger after the overcharging phase ends."
    ),
    30: (
        "• +10% Damage Taken from all sources for enemies affected by Smite's Electrocution."
    ),
    36: (
        "• Landing 5 Weakspot Hits grants your next Ranged Attack a guaranteed Critical Hit.\n"
        "• Stacks last until consumed; triggers once per attack."
    ),
    39: (
        "Spawns a Telekine Shield wall that blocks incoming enemy ranged attacks while allowing allies to fire through it.\n"
        "• Lasts 17.5 seconds. Base Cooldown: 40 seconds. Shield Health: 20.\n"
        "• Blocks hitscan fire, Bomber grenades, Trapper nets, and Flamer direct hits."
    ),
    40: (
        "• Telekine Shield now holds up to 2 charges.\n"
        "• Cooldown: 40 seconds per charge (the second charge recharges once the first is ready)."
    ),
    41: (
        "• 10% Toughness per second replenishes for Allies inside your Telekine Shield.\n"
        "• +50% Toughness Damage Reduction for 5 seconds for Allies inside your Telekine Shield when it dissipates."
    ),
    42: (
        "Telekine Shield now forms a 6-meter spherical dome protecting from all angles.\n"
        "• Lasts 25 seconds.\n"
        "• Cooldown is increased to 60 seconds."
    ),
    43: (
        "Telekine Shield has a 20% chance to Electrocute enemies passing through it (100% vs Specialists and Monstrosities, which also damage the shield).\n"
        "• Deals 250 Base Damage and Staggers non-Monstrosity enemies."
    ),
    44: "• +15 Toughness.",
    45: (
        "Killing an Elite or Specialist grants a Warp Charge for 25 seconds (max 4 stacks).\n"
        "• +4% Base Damage per Warp Charge (up to +16%).\n"
        "• Your next Combat Ability consumes all Warp Charges, reducing its Cooldown by 7.5% per Warp Charge."
    ),
    46: (
        "Periodically Marks enemies within 40 meters (inside a 60° forward Line-of-Sight cone).\n"
        "On Killing a Marked Enemy:\n"
        "• 25% Toughness restored over 2.5 seconds (10%/s), +20% Movement Speed, and Ranged Dodge Immunity for 2.5 seconds.\n"
        "• +1 Precision Stack for 5 seconds (max 15 stacks; decays 1 stack at a time).\n"
        "• Each Precision Stack grants +1% Damage, +2% Critical Damage, and +2.5% Weakspot Damage."
    ),
    47: (
        "Kills have a 10% chance to Empower your next Blitz:\n"
        "• Brain Rupture: +50% Damage, -100% Peril Cost, -50% Cast Time.\n"
        "• Smite: +200% Damage, 50% faster jump spread.\n"
        "• Assail: -100% Peril Cost, increased Damage, costs 0 charges, and can be cast at 100% Peril."
    ),
    50: "• +5% chance to gain Empowered Psionics on Kill (increases from 10% to 15%).",
    51: "• 20% Toughness replenishes for you and Allies in Coherency on using your Blitz while Empowered Psionics is active.",
    52: "• Guaranteed chance to gain Empowered Psionics on Elite Kills.",
    53: "• +10 Maximum Precision Stacks for Disrupt Destiny (increases from 15 to 25).",
    54: "• 100% chance to instantly Quell 5% Peril on killing enemies Marked by Disrupt Destiny.",
    55: "• +5 seconds duration for Disrupt Destiny Precision Stacks (increases from 5s to 10s).",
    56: "• You can now hold up to 3 Stacks of Empowered Psionics.",
    59: "• +2 Maximum Warp Charges (increases from 4 to 6).",
    60: "• Weakspot Kills grant 2 additional Precision Stacks of Disrupt Destiny.",
    61: "• +15 Toughness.",
    62: "• +5% Toughness Damage Reduction.",
    63: (
        "Scrier's Gaze prevents overloading from Perils of the Warp during its 10-second lingering effect.\n"
        "• Allows executing Peril-generating actions at 100% Peril without self-exploding (plus the 1.5s base grace period)."
    ),
    69: "• +15% Warp Attack Damage.",
    70: "• While below 75% Peril, Non-Warp Weapon Hits generate +2% Peril per hit (capped at 75% Peril).",
    75: (
        "• Enemies hit by your Force Staff Primary Attack take +6% Warp Damage per stack.\n"
        "• Stacks up to 5 times (+30% Warp Damage Taken) for 10 seconds."
    ),
    81: "• +20% Blitz Damage (Brain Rupture, Smite, and Assail).",
}

# Every non-start node (1..81) mapped to [(trigger_id, effect_id, condition, numeric_value_or_None, unit_or_None)]
PAIRS = {
    1: [
        ("warp_attack", "toughness_replenish", "7.5% Toughness on Warp Attack kill", 7.5, "%"),
    ],
    2: [
        ("peril_state", "toughness_replenish", "4% Toughness per 10% Peril quelled or generated (0.4x multiplier)", 4, "%"),
    ],
    3: [
        ("melee_hit", "toughness_replenish", "2.5% instant Toughness on Melee hit (once per swing)", 2.5, "%"),
        ("weakspot", "toughness_replenish", "15% Toughness over 3s on Melee Weakspot kill", 15, "%"),
    ],
    4: [
        ("crit", "toughness_replenish", "10% Toughness over 4s on Critical Hit", 10, "%"),
        ("crit", "mobility_utility", "+5% Movement Speed x3 stacks (+15% max) for 4s on Crit", 15, "%"),
    ],
    5: [
        ("elite_special_kill", "soulblaze", "2 Soulblaze stacks to all enemies within 4m on Elite/Specialist kill", 2, "stacks"),
    ],
    6: [
        ("always_on", "peril_control", "-10% Peril Generation", 10, "%"),
        ("melee_kill", "peril_control", "10% chance to Quell 10% Peril on any Kill", 10, "%"),
        ("ranged_kill", "peril_control", "10% chance to Quell 10% Peril on any Kill", 10, "%"),
    ],
    7: [
        ("crit", "damage_bonus", "+3% Damage x5 stacks (+15% max) for 10s on Critical Attack", 15, "%"),
    ],
    8: [
        ("elite_special_kill", "damage_bonus", "100% chance on Hit vs Elite/Special/Boss to trigger Brain Rupture (12s ICD)", None, None),
    ],
    9: [
        ("blitz_grenade", "damage_bonus", "+150% Brain Rupture Damage vs single target (auto-Weakspot, high armor pen)", 150, "%"),
        ("blitz_grenade", "stagger_suppress", "Staggers non-Monstrosity targets at 50% charge and on impact", None, None),
    ],
    10: [
        ("blitz_grenade", "damage_bonus", "Homing warp shards (225 primary / 380 aimed; 10 charges, 3s regen)", None, None),
        ("blitz_grenade", "cleave_impact", "Piercing homing projectiles that can Crit", None, None),
    ],
    11: [
        ("blitz_grenade", "cleave_impact", "+50% Assail hit-mass cleave & impact pierce", 50, "%"),
    ],
    12: [
        ("blitz_grenade", "electrocution", "Chain bio-lightning arcs up to 16m, Electrocuting and locking down hordes", None, None),
        ("blitz_grenade", "stagger_suppress", "High continuous Stagger and pushback on release", None, None),
    ],
    13: [
        ("coherency", "damage_bonus", "+10% Damage vs Elites (Coherency Aura)", 10, "%"),
        ("coherency", "team_utility", "Shared +10% Elite Damage with Allies in Coherency", None, None),
    ],
    14: [
        ("combat_ability", "attack_speed", "+75% Brain Rupture charge speed for 10s after Combat Ability", 75, "%"),
        ("combat_ability", "peril_control", "-50% Brain Rupture Peril generation for 10s after Combat Ability", 50, "%"),
    ],
    15: [
        ("coherency", "cooldown_reduction", "+10% Ability Cooldown Reduction (Coherency Aura)", 10, "%"),
        ("coherency", "team_utility", "Shared +10% Ability CDR with Allies in Coherency", None, None),
    ],
    16: [
        ("combat_ability", "peril_control", "Quells 50% Peril immediately (can cancel Overload)", 50, "%"),
        ("combat_ability", "stagger_suppress", "30m cone shout that Staggers enemies through walls (30s CD)", None, None),
    ],
    17: [
        ("combat_ability", "damage_bonus", "+10% base + up to +30% stacking Damage (+40% max) in Scrier's Gaze (10s linger)", 40, "%"),
        ("combat_ability", "crit_chance", "+20% Critical Chance while in Scrier's Gaze", 20, "%"),
        ("combat_ability", "tdr", "+20% Toughness Damage Reduction while in Scrier's Gaze", 20, "%"),
        ("combat_ability", "toughness_replenish", "2.5% Toughness/s while in Scrier's Gaze", 2.5, "%/s"),
        ("combat_ability", "peril_control", "Quells 50% Peril on activation (25s CD)", 50, "%"),
        ("combat_ability", "immunities", "Suppression Immunity while in Scrier's Gaze", None, None),
    ],
    18: [
        ("combat_ability", "peril_control", "-1% Peril Generation per enemy hit by Venting Shriek (up to -25% for 5s)", 25, "%"),
    ],
    19: [
        ("combat_ability", "damage_bonus", "Enemies hit by Venting Shriek take +10% Damage for 8s", 10, "%"),
        ("combat_ability", "all_dr", "Enemies hit by Venting Shriek deal -10% Damage for 8s", 10, "%"),
    ],
    20: [
        ("combat_ability", "soulblaze", "Venting Shriek applies 1–6 Soulblaze stacks based on Peril", 6, "stacks"),
    ],
    21: [
        ("combat_ability", "damage_bonus", "+1% Finesse Damage/s in Scrier's Gaze (+30% max, 10s linger)", 30, "%"),
        ("weakspot", "damage_bonus", "Weakspot Kills grant +1 extra Scrier's Gaze stack", None, None),
    ],
    22: [
        ("combat_ability", "mobility_utility", "+20% Movement Speed while overcharging in Scrier's Gaze", 20, "%"),
    ],
    23: [
        ("always_on", "cooldown_reduction", "+30% Assail charge replenish speed (3s -> 2.31s)", 30, "%"),
    ],
    24: [
        ("coherency", "crit_chance", "+5% Critical Hit Chance (Coherency Aura)", 5, "%"),
        ("coherency", "team_utility", "Shared +5% Crit Chance with Allies in Coherency", None, None),
    ],
    25: [
        ("target_burning", "soulblaze", "Soulblaze deaths spread up to 4 Soulblaze stacks within 15m", 4, "stacks"),
    ],
    26: [
        ("elite_special_kill", "cooldown_reduction", "+50% Ability Cooldown Regeneration (+0.5s/s) for 3s on personal Elite/Special kill", 50, "%"),
    ],
    27: [
        ("always_on", "mobility_utility", "+5% Movement Speed", 5, "%"),
        ("peril_state", "immunities", "No Movement Speed penalty while Quelling Peril or Reloading", None, None),
    ],
    28: [
        ("melee_kill", "damage_bonus", "+5% Warp Damage x5 (+25% max) for 10s on non-Warp kill", 25, "%"),
        ("ranged_kill", "damage_bonus", "+5% Warp Damage x5 (+25% max) for 10s on non-Warp kill", 25, "%"),
        ("warp_attack", "damage_bonus", "+5% non-Warp Damage x5 (+25% max) for 10s on Warp kill", 25, "%"),
    ],
    29: [
        ("combat_ability", "peril_control", "-20% Peril Generated and +70% Active Quelling while in Scrier's Gaze", 20, "%"),
    ],
    30: [
        ("blitz_grenade", "damage_bonus", "+10% Damage Taken from all sources on Smite-Electrocuted enemies", 10, "%"),
    ],
    31: [
        ("peril_state", "tdr", "+10% base to +33% Toughness DR scaling linearly with Peril (0–100%)", 33, "%"),
    ],
    32: [
        ("always_on", "block_stamina", "+1 Effective Dodge & +50% Dodge linger duration (0.2s -> 0.3s)", 1, "flat"),
    ],
    33: [
        ("crit", "immunities", "Count as Dodging against Ranged Attacks for 1s on Critical Hit", None, None),
    ],
    34: [
        ("always_on", "peril_control", "+30% Active Quell Speed", 30, "%"),
    ],
    35: [
        ("peril_state", "damage_bonus", "Up to +20% Damage linearly scaling with Peril (0–100%)", 20, "%"),
    ],
    36: [
        ("weakspot", "crit_chance", "5 Weakspot Hits grant next Ranged Attack a guaranteed Critical Hit", 100, "%"),
    ],
    37: [
        ("always_on", "team_utility", "+75% Coherency Aura radius", 75, "%"),
    ],
    38: [
        ("block", "block_stamina", "Below 97% Peril, Blocking builds Peril (25% of Stamina cost) instead of spending Stamina", None, None),
    ],
    39: [
        ("combat_ability", "team_utility", "Deploy 17.5s directional Telekine Shield blocking ranged fire, nets, and grenades (40s CD)", None, None),
    ],
    40: [
        ("always_on", "cooldown_reduction", "+1 Telekine Shield charge (2 charges max, 40s CD)", 1, "flat"),
    ],
    41: [
        ("combat_ability", "toughness_replenish", "10% Toughness/s for Allies inside Telekine Shield", 10, "%/s"),
        ("combat_ability", "tdr", "+50% Toughness DR for 5s when Telekine Shield dissipates", 50, "%"),
    ],
    42: [
        ("combat_ability", "team_utility", "Telekine Shield becomes a 6m 360° Dome lasting 25s (60s CD)", None, None),
    ],
    43: [
        ("combat_ability", "electrocution", "20% chance (100% vs Specials/Bosses) to Electrocute enemies touching Telekine Shield", None, None),
    ],
    44: [
        ("always_on", "max_stats", "+15 Toughness", 15, "flat"),
    ],
    45: [
        ("elite_special_kill", "damage_bonus", "+4% Damage per Warp Charge (4 max = +16%, 25s duration)", 16, "%"),
        ("combat_ability", "cooldown_reduction", "Consumes Warp Charges for 7.5% Ability CDR per stack (30% at 4 stacks)", 30, "%"),
    ],
    46: [
        ("tag_ping", "damage_bonus", "Marked kills grant Precision stacks (+1% Damage, +2.5% Weakspot/stack; 15 max)", 15, "%"),
        ("tag_ping", "crit_chance", "+2% Crit Damage per Precision stack (+30% at 15 stacks)", 30, "%"),
        ("tag_ping", "toughness_replenish", "25% Toughness over 2.5s on Marked kill", 25, "%"),
        ("tag_ping", "mobility_utility", "+20% Movement Speed for 2.5s on Marked kill", 20, "%"),
        ("tag_ping", "immunities", "Count as Dodging against Ranged Attacks for 2.5s on Marked kill", None, None),
    ],
    47: [
        ("melee_kill", "damage_bonus", "10% chance on Kill to Empower next Blitz (+50% BR / +200% Smite / boosted Assail)", 50, "%"),
        ("ranged_kill", "damage_bonus", "10% chance on Kill to Empower next Blitz", 50, "%"),
        ("blitz_grenade", "peril_control", "Empowered Brain Rupture & Assail cost 0 Peril (and 0 Assail charges)", 100, "%"),
    ],
    48: [
        ("peril_state", "peril_control", "-8% Peril Generation per Warp Charge (-32% at 4 / -48% at 6)", 32, "%"),
    ],
    49: [
        ("peril_state", "toughness_replenish", "30% Toughness over 5s (6%/s) whenever gaining a Warp Charge", 30, "%"),
    ],
    50: [
        ("melee_kill", "damage_bonus", "+5% Empowered Psionics proc chance on Kill (10% -> 15%)", 5, "%"),
        ("ranged_kill", "damage_bonus", "+5% Empowered Psionics proc chance on Kill (10% -> 15%)", 5, "%"),
    ],
    51: [
        ("blitz_grenade", "toughness_replenish", "20% Toughness for you and Allies in Coherency on Empowered Blitz use", 20, "%"),
        ("coherency", "team_utility", "Shared 20% Toughness burst on Empowered Blitz use", None, None),
    ],
    52: [
        ("elite_special_kill", "damage_bonus", "100% chance to gain Empowered Psionics on Elite Kill", None, None),
    ],
    53: [
        ("tag_ping", "damage_bonus", "+10 Max Disrupt Destiny Precision stacks (15 -> 25 = +25% Dmg / +62.5% Weakspot)", 10, "%"),
    ],
    54: [
        ("tag_ping", "peril_control", "Instantly Quell 5% Peril on killing a Marked enemy", 5, "%"),
    ],
    55: [
        ("tag_ping", "damage_bonus", "+5s Disrupt Destiny Precision stack duration (5s -> 10s)", None, None),
    ],
    56: [
        ("blitz_grenade", "cooldown_reduction", "Hold up to 3 Empowered Psionics charges", 3, "stacks"),
    ],
    57: [
        ("target_burning", "peril_control", "10% chance to gain a Warp Charge when any Soulblazed enemy dies (global)", None, None),
    ],
    58: [
        ("coherency", "peril_control", "4% chance to gain a Warp Charge on any Kill in Coherency", None, None),
    ],
    59: [
        ("elite_special_kill", "damage_bonus", "+2 Max Warp Charges (4 -> 6 = +24% Damage & 45% CDR)", 8, "%"),
    ],
    60: [
        ("weakspot", "damage_bonus", "Weakspot Kills grant +2 extra Disrupt Destiny Precision stacks", None, None),
    ],
    61: [
        ("always_on", "max_stats", "+15 Toughness", 15, "flat"),
    ],
    62: [
        ("always_on", "tdr", "+5% Toughness Damage Reduction", 5, "%"),
    ],
    63: [
        ("combat_ability", "peril_control", "Prevents Peril Overload during Scrier's Gaze 10s linger (+1.5s grace)", None, None),
        ("combat_ability", "unkillable", "Cannot self-explode from Peril while Warp Unbound lingers", None, None),
    ],
    64: [
        ("always_on", "attack_speed", "+10% Melee Attack Speed", 10, "%"),
    ],
    65: [
        ("peril_state", "cleave_impact", "Up to +100% Cleave scaling with current Peril", 100, "%"),
    ],
    66: [
        ("target_burning", "crit_chance", "+5% Critical Hit Chance for 5s when an enemy dies with Soulblaze", 5, "%"),
        ("target_burning", "toughness_replenish", "15% Toughness over 5s (3%/s) when an enemy dies with Soulblaze", 15, "%"),
    ],
    67: [
        ("weakspot", "peril_control", "Quell 10% Peril and -80% Peril Generation for 4s on Melee Weakspot Kill", 80, "%"),
    ],
    68: [
        ("always_on", "damage_bonus", "+20% Damage vs Ogryns and Monstrosities", 20, "%"),
    ],
    69: [
        ("always_on", "damage_bonus", "+15% Warp Attack Damage", 15, "%"),
    ],
    70: [
        ("melee_hit", "peril_control", "Non-Warp weapon hits generate +2% Peril while below 75% Peril", 2, "%"),
        ("ranged_hit", "peril_control", "Non-Warp weapon hits generate +2% Peril while below 75% Peril", 2, "%"),
    ],
    71: [
        ("peril_state", "ammo_reload", "+30% Reload Speed while below 80% Peril (generates up to 15% Peril on reload)", 30, "%"),
    ],
    72: [
        ("heavy_attack", "electrocution", "Heavy Melee Attacks Electrocute enemies over time", None, None),
    ],
    73: [
        ("peril_state", "unkillable", "Overloading no longer downs you (costs 1 Wound corruption unless killing an Elite)", None, None),
        ("peril_state", "damage_bonus", "+100% Overload Explosion Damage and +25% Radius", 100, "%"),
    ],
    74: [
        ("warp_attack", "damage_bonus", "+20% Force Staff Primary Damage after charged Secondary; +10% Secondary after Primary (5s)", 20, "%"),
    ],
    75: [
        ("warp_attack", "damage_bonus", "Force Staff Primary applies +6% Warp Damage Taken debuff x5 (+30% max) for 10s", 30, "%"),
    ],
    76: [
        ("damage_taken", "all_dr", "Converts 25% of Damage Taken into Peril while below 97% Peril", 25, "%"),
    ],
    77: [
        ("always_on", "all_dr", "+10% All-Damage Resistance", 10, "%"),
        ("peril_state", "immunities", "Melee & Ranged Stun Immunity at >=97% Peril and for 4s after dropping below", None, None),
    ],
    78: [
        ("always_on", "peril_control", "-40% Peril Generation (tradeoff: -30% Toughness Replenishment)", 40, "%"),
    ],
    79: [
        ("always_on", "max_stats", "+2 Stamina (-80% Passive Quelling)", 2, "flat"),
        ("always_on", "toughness_replenish", "+25% Toughness Replenishment modifier", 25, "%"),
    ],
    80: [
        ("peril_state", "rending", "Up to +20% Rending on Warp Attacks scaling with Peril (0–100%)", 20, "%"),
    ],
    81: [
        ("always_on", "damage_bonus", "+20% Blitz Damage (Brain Rupture, Smite, Assail)", 20, "%"),
    ],
}

# Concise 1-3 line code-verified mechanics notes for non-stat nodes
CODEX = {
    1: "`psyker_toughness_on_warp_kill` (`proc_buff`): triggers on `on_hit` filtered by `CheckProcFunctions.on_warp_kill`, replenishing `7.5%` Toughness immediately.",
    2: "`psyker_toughness_on_vent` + `psyker_toughness_on_warp_generation`: fires on `on_warp_charge_changed` for both Peril gain and quell, replenishing `abs(delta) * 0.4` Toughness.",
    3: "`psyker_toughness_on_melee`: on `on_melee_hit`, melee weakspot kills apply `psyker_toughness_on_melee_buff` (`15%` over 3s); other melee hits restore `2.5%` instant Toughness on `target_index == 1`.",
    4: "`psyker_crits_regen_toughness_movement_speed`: listens to `on_critical_strike` + `on_hit`, applying `psyker_stacking_movement_buff` (`+5%` move speed x3, 4s) and `10%` Toughness over 4s.",
    5: "`psyker_elite_kills_add_warpfire`: on Elite/Specialist `on_kill`, queries 4m broadphase around victim and applies 2 stacks of Soulblaze (`warpfire`, cap 31). Skips kills with `damage_type == 'warpfire'` and no `attack_type`.",
    6: "`psyker_chance_to_vent_on_kill`: passive `warp_charge_amount` (`-10%`) plus `10%` chance on `on_kill` to immediately decrease Peril by `10%` via `WarpCharge.decrease_immediate`.",
    7: "`psyker_crits_empower_warp` -> `psyker_crits_empower_warp_buff`: grants `+3%` `stat_buffs.damage` per stack, `max_stacks = 5` (`+15%`), 10s refreshing duration on critical hit.",
    8: "`psyker_smite_on_hit`: `100%` proc chance on `on_hit` vs Elites/Specialists/Monstrosities with `cooldown_duration = 12s`, spawning a free `psyker_smite_kill` Brain Rupture hit.",
    9: "`psyker_brain_burst_improved`: sets `stat_buffs.smite_damage_multiplier = 1.5` (`+150%` Brain Rupture damage). Auto-targets weakspot; cannot Crit.",
    10: "`psyker_knife_replenishment` (`psyker_throwing_knives`): 10 max charges, `resource_cost_per_charge = 3s`, disables grenade pickups. Can Crit; primary 10% Peril, secondary 25% Peril.",
    11: "`psyker_throwing_knives_piercing`: grants `+0.5` `psyker_smite_max_hit_mass_attack_modifier` and `impact_modifier` so Assail shards cleave more targets.",
    12: "`psyker_increased_chain_lightning_size` (`psyker_chain_lightning`): 16m chain lightning blitz with continuous Electrocution stagger; auto-quells ~8.5% at 100% Peril instead of exploding.",
    13: "`psyker_aura_damage_vs_elites`: Coherency aura (`max_stacks = 1`) granting `+10%` `damage_vs_elites` to you and allies in Coherency.",
    14: "`psyker_ability_increase_brain_burst_speed`: on `on_combat_ability`, applies `psyker_efficient_smites` (`+75%` charge speed, `-50%` Peril cost for 10s).",
    15: "`psyker_aura_ability_cooldown_improved`: Coherency aura (`max_stacks = 1`) granting `+10%` `combat_ability_resource_cost_per_use_modifier` (CDR).",
    16: "`psyker_discharge_shout_improved` (`shout_warp_charge_vent_improved`): 30s CD, 30m cone shout through walls, immediately vents `50%` Peril and can interrupt Overload.",
    17: "`psyker_overcharge_stance` + `psyker_overcharge_reduced_toughness_damage_taken`: 25s CD (cooldown regen paused while overcharging), vents 50% Peril, grants `+10%` Damage, `+20%` Crit, `+10%` Weakspot, `0.8` TDR (`+20%`), 2.5% Toughness/s, Suppression Immunity, and `+1%/s` Damage up to `+30%` (only the stacking bonus lingers 10s).",
    18: "`psyker_shout_reduces_warp_generation` -> `psyker_shout_warp_generation_reduction`: on `on_psyker_shout_finish`, adds 1 stack per enemy hit (`max_stacks = 25`, 5s duration, `warp_charge_amount = 0.99`/stack).",
    19: "`psyker_discharge_damage_debuff` (`special_rule`): enemies hit by Venting Shriek take `+10%` damage and deal `-10%` damage for 8s.",
    20: "`psyker_shout_applies_warpfire`: applies `clamp(ceil(peril_percent * 6), 1, 6)` Soulblaze stacks to enemies hit by Venting Shriek.",
    21: "`psyker_overchage_stance_weakspot_kills` (`special_rule`): weakspot kills add +1 Scrier's Gaze stack, and each stack also grants `+1%` Finesse Damage (up to `+30%`, 10s linger).",
    22: "`psyker_overcharge_increased_movement_speed`: conditional `+20%` `movement_speed` while `keywords.psyker_overcharge` is active (does not linger).",
    23: "`psyker_reduced_throwing_knife_cooldown`: passive `+30%` `stat_buffs.grenade_ability_resource_regen_modifier` (`3s / 1.3 = 2.31s` per shard).",
    24: "`psyker_aura_crit_chance_aura`: Coherency aura (`max_stacks = 1`) granting `+5%` `critical_strike_chance`.",
    25: "`psyker_spread_warpfire_on_kill` (`special_rule`): dying Soulblazed enemies spread up to 4 Soulblaze stacks within `15m` (capped at victim's stacks and target's 4-stack ceiling; 1 stack spreads 0).",
    26: "`psyker_aura_cooldown_reduction_on_elite_kill` -> `psyker_cooldown_buff`: on personal Elite/Specialist `on_minion_death`, restores `0.5s` Combat Ability charge every `1s` for `3s` (`max_stacks = 1`, refreshing).",
    27: "`psyker_venting_improvements`: passive `+5%` `movement_speed` plus removes movement speed slowdown while quelling Peril or reloading.",
    28: "`psyker_kills_stack_other_weapon_damage`: non-Warp kills stack `psyker_cycle_stacking_warp_damage` (`+5%` x5, 10s); Warp kills stack `psyker_cycle_stacking_non_warp_damage` (`+5%` x5, 10s).",
    29: "`psyker_overcharge_reduced_warp_charge`: conditional `warp_charge_amount = 0.8` (`-20%` Peril gen) and `vent_warp_charge_speed = 0.7` (`+70%` active quell) while `keywords.psyker_overcharge` is active.",
    30: "`psyker_chain_lightning_improved_target_buff`: enemies electrocuted by Smite (or Charged Strike) take `+10%` increased damage from all sources.",
    31: "`psyker_warp_charge_reduces_toughness_damage_taken`: lerps `toughness_damage_taken_multiplier` linearly from `0.90` (`+10%` TDR) at 0% Peril to `0.67` (`+33%` TDR) at 100% Peril.",
    32: "`psyker_improved_dodge`: passive `+1` `extra_consecutive_dodges` and `+50%` `dodge_linger_time_modifier` (0.2s -> 0.3s).",
    33: "`psyker_dodge_after_crits`: on critical hit (`on_critical_strike` + `on_hit`), grants `keywords.count_as_dodge_vs_ranged` for `active_duration = 1s`.",
    34: "`psyker_increased_vent_speed`: passive `+30%` `vent_warp_charge_speed` (Active Quelling only).",
    35: "`psyker_warp_charge_increase_force_weapon_damage`: lerps `stat_buffs.damage` linearly from `0%` at 0% Peril to `+20%` at 100% Peril (applies to all damage, not just Force weapons).",
    36: "`psyker_guaranteed_crit_on_multiple_weakspot_hits` -> `psyker_guaranteed_ranged_shot_on_stacked`: at `weakspot_crit_stacks = 5`, grants `keywords.guaranteed_ranged_critical_strike` until next ranged shot.",
    37: "`psyker_coherency_aura_size_increase`: passive `+75%` `coherency_radius_modifier`.",
    38: "`psyker_block_costs_warp_charge`: grants `keywords.block_gives_warp_charge` below 97% Peril with `warp_charge_block_cost = 0.25` (25% of blocked Stamina cost converted to Peril).",
    39: "`psyker_force_field`: 40s CD, deploys 17.5s directional shield (20 HP) blocking ranged projectiles, Bomber grenades, Trapper nets, and Flamer direct hits.",
    40: "`psyker_combat_ability_extra_charge`: grants `+1` `ability_extra_charges` (`max_charges = 2`, 40s CD per charge) for Telekine Shield.",
    41: "`psyker_boost_allies_in_sphere` (`special_rule`): allies inside Telekine Shield regenerate `10%` Toughness/s and gain `+50%` TDR for 5s when it dissipates.",
    42: "`psyker_sphere_shield` (`special_rule`): converts Telekine Shield into a 6m 360° Dome lasting 25s (`psyker_force_field_dome`, 60s CD).",
    43: "`psyker_shield_stun_passive`: on `on_unit_touch_force_field`, 20% chance (100% vs Specialists/Monstrosities) to apply `psyker_stun_effect` Electrocution.",
    45: "`psyker_passive_souls_from_elite_kills` + `psyker_souls`: Elite/Specialist kills grant Warp Charges (`base_max_souls = 4`, `soul_duration = 25s`), `+4%` Damage/stack; Combat Ability spends all charges for `7.5%` CDR each.",
    46: "`psyker_marked_enemies_passive`: marks LoS enemies within 40m (60° cone); personal Marked kills restore 25% Toughness (2.5s), `+20%` Move Speed (2.5s), `count_as_dodge_vs_ranged` (2.5s), and 1 Precision stack (`max_stacks = 15`, 5s decaying 1 at a time: `+1%` Dmg, `+2%` Crit Dmg, `+2.5%` Weakspot Dmg).",
    47: "`psyker_empowered_grenades_passive`: `empowered_chain_lightning_chance = 10%` on kill to Empower next Blitz (`+50%` BR & 0 Peril, `+200%` Smite & 50% faster jump, or free boosted Assail).",
    48: "`psyker_reduced_warp_charge_cost_and_venting_speed`: reduces `warp_charge_amount` by `-8%` per active Warp Charge.",
    49: "`psyker_toughness_on_soul` (`special_rule`): gaining any Warp Charge restores `30%` Toughness over 5s (`6%/s`, refreshing).",
    50: "`psyker_empowered_grenades_passive_improved`: intended to raise Empowered Psionics kill proc chance from `10%` to `15%`, but bugged in Patch 1.14.1 (`on_kill` still checks the `0.10` local upvalue).",
    51: "`psyker_empowered_grenades_toughness_on_attack` (`special_rule`): spending an Empowered Psionics stack replenishes `20%` Toughness to you and Allies in Coherency.",
    52: "`psyker_empowered_grenades_stack_on_elite_kills` (`special_rule`): Elite kills guarantee an Empowered Psionics stack.",
    53: "`psyker_mark_increased_max_stacks` (`special_rule`): raises Disrupt Destiny Precision `max_stacks` from `15` to `25`.",
    54: "`psyker_mark_kills_can_vent` (`special_rule`): killing a Marked enemy immediately quells `5%` Peril (`chance_to_vent_warp_charge_percent = 0.05`).",
    55: "`psyker_mark_increased_duration` (`special_rule`): increases Disrupt Destiny Precision stack duration from `5s` to `10s`.",
    56: "`psyker_empowered_grenades_increased_max_stacks` (`special_rule`): increases max Empowered Psionics charges from `1` to `3`.",
    57: "`psyker_soul_on_warpfire_kill`: `10%` chance on `on_minion_death` of any Soulblazed enemy (global range) to grant a Warp Charge.",
    58: "`psyker_aura_souls_on_kill`: `4%` chance on any `on_minion_death` in Coherency to grant a Warp Charge.",
    59: "`psyker_increased_max_souls` (`special_rule`): increases max Warp Charges from `4` to `6` (`max_souls_talent = 6`).",
    60: "`psyker_mark_weakspot_kills` (`special_rule`): Weakspot kills grant `+2` extra Disrupt Destiny Precision stacks.",
    63: "`psyker_overcharge_stance_infinite_casting` (`special_rule`): prevents Peril Overload during the 10s Scrier's Gaze linger window (plus 1.5s base `cooloff_duration`).",
    64: "`psyker_melee_attack_speed`: passive `+10%` `stat_buffs.melee_attack_speed` (melee only despite short tooltip).",
    65: "`psyker_cleave_from_peril`: lerps `max_hit_mass_attack_modifier` up to `+100%` linearly with current Peril.",
    66: "`psyker_killing_enemy_with_warpfire_boosts` -> `psyker_killing_enemy_with_warpfire_boosts_boost_buff`: on global `on_minion_death` of a Soulblazed enemy, grants `+5%` Crit Chance and `15%` Toughness over 5s.",
    67: "`psyker_melee_weaving`: on `CheckProcFunctions.on_melee_weakspot_kills`, immediately quells `10%` Peril and grants `-80%` `warp_charge_amount` for `4s`.",
    68: "`psyker_damage_vs_ogryns_and_monsters`: passive `+20%` `stat_buffs.damage_vs_ogryn_and_monsters`.",
    69: "`psyker_increased_warp_damage`: passive `+15%` `stat_buffs.warp_damage`.",
    70: "`psyker_weapon_attacks_peril_equilibrium`: on damaging non-Warp melee/ranged `on_hit` while below `75%` Peril, generates `+2%` Peril per hit (clamped to `0.75`) and emits `on_warp_charge_changed`.",
    71: "`psyker_reload_speed_warp`: conditional `+30%` `reload_speed` while `current_percentage <= 0.80`; generates up to `15%` Peril on reload proportional to ammo restored.",
    72: "`psyker_chain_lightning_heavy_attacks`: on `CheckProcFunctions.on_heavy_hit`, applies `psyker_heavy_swings_shock` (or `_improved` with Enfeeble).",
    73: "`psyker_alternative_peril_explosion` (`psyker_no_knock_down_overload`): `+100%` Overload damage, `+25%` radius, `+65%` explosion speed; prevents knockdown at the cost of 1 Wound corruption (negated if explosion kills an Elite).",
    74: "`psyker_force_staff_bonus`: on `on_action_finish`, charged Force Staff Secondary grants `+20%` Primary damage (5s) and Primary grants `+10%` Secondary damage (5s).",
    75: "`psyker_force_staff_quick_attack_bonus` -> `psyker_force_staff_quick_attack_debuff`: Force Staff Primary hits apply `warp_damage_taken_multiplier = 1.06` (`+6%` per stack, `max_stacks = 5`, 10s).",
    76: "`psyker_damage_to_peril_conversion`: on `on_damage_taken` while below `97%` Peril, converts `25%` of incoming damage into Peril (scaled by `warp_charge_amount`, capped at `97%` so it cannot explode you).",
    77: "`psyker_damage_resistance_stun_immunity`: passive `damage_taken_multiplier = 0.9` (`+10%` All-DR) plus `keywords.stun_immune` at `>=97%` Peril and for `4s` after dropping below.",
    78: "`psyker_warp_glass_cannon`: passive `-40%` `warp_charge_amount` paired with `-30%` `toughness_replenish_multiplier` (affects melee kills and talent replenishment).",
    79: "`psyker_stat_mix`: passive `+2` `stamina_modifier`, `+25%` `toughness_replenish_modifier`, and `-80%` `warp_charge_dissipation_multiplier` (passive quelling).",
    80: "`psyker_warp_attacks_rending`: lerps `warp_attacks_rending_multiplier` linearly up to `+20%` at 100% Peril.",
    81: "`psyker_increased_blitz_damage`: passive `+20%` `smite_damage`, `chain_lightning_damage`, and `psyker_throwing_knives_damage_multiplier`.",
}

# Lua-verified alerts (exact {"level": "bug"|"hidden"|"note", "text": ...} schema)
ALERTS = {
    2: [
        {
            "level": "note",
            "text": "Lua applies `abs(percentage_change) * 0.4` on `on_warp_charge_changed` for both Peril gain and Peril quell (4% Toughness per 10% Peril swing = 40% per 100% Peril), including Peril generated by `Just a Dream` and `Peril Equilibrium`.",
        },
    ],
    3: [
        {
            "level": "hidden",
            "text": "`psyker_toughness_on_melee` checks `if weakspot_kill ... elseif params.target_index == 1`: killing the first target hit (`target_index == 1`) with a melee weakspot blow grants the 15% over 3s HoT and skips the 2.5% instant Toughness.",
        },
    ],
    5: [
        {
            "level": "hidden",
            "text": "`psyker_elite_kills_add_warpfire` skips kills where `damage_type == 'warpfire' and not params.attack_type` — pure Soulblaze DoT ticks cannot infinitely chain-proc Perilous Combustion (though Burn, Bleed, and direct hits still proc it).",
        },
    ],
    7: [
        {
            "level": "note",
            "text": "Despite the internal buff name `psyker_crits_empower_warp_buff`, `stat_buffs.damage = 0.03` (+15% at 5 stacks) boosts all damage types (melee, ranged, Warp, and active DoTs), gated to 1 stack per critical swing/shot via `on_critical_strike`.",
        },
    ],
    8: [
        {
            "level": "hidden",
            "text": "`psyker_smite_on_hit.check_proc_func` explicitly ignores Poxbursters (`if breed.tags.bomber then return end`), preventing accidental point-blank Poxburster detonations or wasted 12s cooldowns.",
        },
    ],
    17: [
        {
            "level": "hidden",
            "text": "`psyker_abilities.psyker_overcharge_stance` pauses passive cooldown regeneration while `psyker_overcharge_stance` is active, resuming during the 10s linger window. Only the `+1%/stack` Damage (+ Finesse with Precognition) lingers; Crit, TDR, Weakspot, Toughness/s, and Suppression Immunity end when overcharging stops.",
        },
    ],
    19: [
        {
            "level": "note",
            "text": "`psyker_discharge_damage_debuff` applies `stat_buffs.damage = -0.1` and `damage_taken_multiplier = 1.1` directly to hit enemies for 8s — an enemy outgoing damage debuff that reduces damage dealt to the entire team rather than a personal `damage_taken_multiplier`.",
        },
    ],
    23: [
        {
            "level": "note",
            "text": "`psyker_talents.psyker_throwing_knives_cast_speed` only grants `psyker_reduced_throwing_knife_cooldown` (+30% `grenade_ability_resource_regen_modifier`, reducing shard recharge from 3s to 2.31s); `psyker_throwing_knife_stacking_speed_buff` exists in `format_values` only and is never applied.",
        },
    ],
    25: [
        {
            "level": "hidden",
            "text": "Spreads within `15m` (`talent_settings_2.offensive_2_2.distance = 15`), dividing up to 4 Soulblaze stacks across nearby valid targets without raising any recipient above 4 total stacks (a victim dying with only 1 stack spreads 0).",
        },
    ],
    26: [
        {
            "level": "note",
            "text": "Despite its legacy name, Patch 1.14.1 `psyker_aura_cooldown_reduction_on_elite_kill` leaves `coherency_extension` unused and checks `attacking_unit == template_context.unit`: only your own Elite/Specialist kills proc `psyker_cooldown_buff` (+0.5s ability cooldown restored per second for 3s, personal only).",
        },
    ],
    28: [
        {
            "level": "hidden",
            "text": "`psyker_cycle_stacking_non_warp_damage` implements non-Warp damage via `stat_buffs.damage = +0.05` and `stat_buffs.warp_damage = -0.05` per stack, meaning non-Warp DoTs (Bleed/Burn) and physical explosions also receive up to +25% damage.",
        },
    ],
    35: [
        {
            "level": "note",
            "text": "Despite internal template name `psyker_warp_charge_increase_force_weapon_damage`, `lerped_stat_buffs[stat_buffs.damage]` increases all outgoing damage (melee, ranged, Warp, and DoTs) up to +20% at 100% Peril.",
        },
    ],
    43: [
        {
            "level": "bug",
            "text": "`psyker_shield_stun_passive` only calls `force_field_health_extension:add_damage(8)` when `is_special` is true (Monstrosities take 100% Electrocution for 0 shield damage), and `psyker_3.combat_ability.damage_per_hit = 1` clamps Specialist contact damage to 1 instead of 8.",
        },
    ],
    46: [
        {
            "level": "hidden",
            "text": "`psyker_marked_enemies_passive_bonus` grants undocumented `keywords.count_as_dodge_vs_ranged` (ranged dodge immunity) for 2.5s on Marked kill, and hitting any Monstrosity or Captain (`tags.monster / captain / cultist_captain`) refreshes Precision stack duration. Only your own killing blows award stacks.",
        },
    ],
    50: [
        {
            "level": "bug",
            "text": "Non-functional in Patch 1.14.1: `psyker_empowered_grenades_passive_improved` clones `psyker_empowered_grenades_passive` and sets `proc_events[on_hit] = 0.15` (which has no `on_hit` handler), while `specific_proc_func.on_kill` still rolls against the hardcoded local upvalue `empowered_chain_lightning_chance = 0.10` (10%).",
        },
    ],
    52: [
        {
            "level": "note",
            "text": "`specific_proc_func.on_kill` checks `params.tags.elite` strictly — Specialist kills do not guarantee an Empowered Psionics stack and roll the base 10% proc chance.",
        },
    ],
    57: [
        {
            "level": "hidden",
            "text": "`psyker_soul_on_warpfire_kill` listens to global `on_minion_death` with no range or Coherency limit and triggers at 10% chance whenever any enemy dies while holding `keywords.warpfire_burning` (regardless of who applied the Soulblaze or landed the killing blow).",
        },
    ],
    64: [
        {
            "level": "note",
            "text": "Tooltip says '+10% Attack Speed', but Lua sets `stat_buffs.melee_attack_speed` (melee weapons only).",
        },
    ],
    66: [
        {
            "level": "hidden",
            "text": "Despite saying 'Killing an enemy with Soulblaze', `psyker_killing_enemy_with_warpfire_boosts` listens to global `on_minion_death` and triggers whenever any enemy anywhere on the map dies while afflicted with `keywords.warpfire_burning` — even if an ally or non-Warp weapon lands the killing blow.",
        },
    ],
    70: [
        {
            "level": "note",
            "text": "`psyker_weapon_attacks_peril_equilibrium` only adds +2% Peril per damaging non-Warp hit (including each cleaved target) while `current_percentage < 0.75` (`else return` at >=75% — it never quells Peril), and fires `on_warp_charge_changed` to proc Quietude.",
        },
    ],
    73: [
        {
            "level": "hidden",
            "text": "`psyker_alternative_peril_explosion` also adds +65% overload animation speed (`overheat_explosion_speed_modifier = 1.65`), requires an Elite kill (`CheckProcFunctions.on_elite_kill`; Specials/Bosses do not count) to waive the 1-Wound Corruption cost, and outright instakills you (`instakill = true`, skipping knockdown) if overloading on your last uncorrupted Wound (`num_wounds() <= 1`) without killing an Elite.",
        },
    ],
    76: [
        {
            "level": "hidden",
            "text": "Peril added by `psyker_damage_to_peril_conversion` is scaled by `warp_charge_amount`, hard-clamped to `math.min(sum, 0.97)` so taking damage can never directly trigger Overload, and emits `on_warp_charge_changed` (proccing Quietude Toughness recovery).",
        },
    ],
}

PRESETS = [
    {
        "id": "shriek-warp-siphon",
        "name": "Soulblaze Purgatus (Warp Siphon)",
        "tagline": "30/30 Warp-Flame Controller · Venting Shriek + Creeping Flames · Seer's Presence · 6-Stack Warp Siphon + Penetration of the Soul",
        "keystone": "Warp Siphon",
        "pickedIds": [
            1, 2, 5, 6, 44,
            9, 8,
            62, 15, 26, 76, 77, 66, 25, 74, 75, 31,
            16, 18, 20,
            61, 69, 80, 35, 34, 68, 45, 48, 59, 57,
        ],
    },
    {
        "id": "dome-empowered-smite",
        "name": "Telekine Anchor (Empowered Psionics)",
        "tagline": "30/30 Havoc Team Support · Telekine Dome + Sanctuary (+50% TDR) · Seer's Presence · 3-Charge Empowered Smite + Enfeeble",
        "keystone": "Empowered Psionics",
        "pickedIds": [
            1, 2, 5, 6, 44,
            12, 30,
            62, 15, 26, 76, 77, 27, 32, 65, 31,
            39, 42, 41,
            61, 38, 69, 68, 35, 34, 81, 47, 52, 51, 56,
        ],
    },
    {
        "id": "gaze-disrupt-destiny",
        "name": "Scrier Duelist (Disrupt Destiny)",
        "tagline": "30/30 High-Crit Skirmisher · Scrier's Gaze + Precognition + Warp Unbound · Prescience Aura · 25-Stack Disrupt Destiny",
        "keystone": "Disrupt Destiny",
        "pickedIds": [
            3, 4, 6, 7, 44,
            10, 23,
            62, 24, 26, 32, 28, 33, 64, 67, 31,
            17, 21, 22, 63,
            61, 35, 36, 38, 71, 79, 46, 53, 54, 60,
        ],
    },
]
