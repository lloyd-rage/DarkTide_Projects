"""
Sanctuary Vault — Shared 4-Quadrant Cross-Class Keyword Library.

All classes compiled by `compile_class_vault.py` inherit these universal
keyword IDs, hex colors, material finishes, stack modes, and feed links.
Individual class specs (`scripts/specs/<class>_spec.py`) may add 1–5
class-specific mechanics via `EXTRA_KEYWORDS` / `EXTRA_EFFECT_FEEDS_TRIGGER`.
Unused keywords are automatically pruned per class at compile time.
"""
from __future__ import annotations

QUADRANTS: dict[str, dict[str, str]] = {
    "active_trigger": {
        "label": "Active Triggers",
        "finish": "metallic",
        "side": "trigger",
        "desc": "Deliberate combat / ability actions",
    },
    "reactive_trigger": {
        "label": "Reactive Triggers",
        "finish": "pastel_gloss",
        "side": "trigger",
        "desc": "Incoming events, thresholds & ambient states",
    },
    "active_effect": {
        "label": "Active Effects",
        "finish": "neon_glow",
        "side": "effect",
        "desc": "Offense, debuffs & proactive power",
    },
    "reactive_effect": {
        "label": "Reactive Effects",
        "finish": "candy_sparkle",
        "side": "effect",
        "desc": "Mitigation, healing, immunities & resource return",
    },
}

# id: (quadrant, label, material_name, hex, code_definition)
SHARED_KEYWORDS: dict[str, tuple[str, str, str, str, str]] = {
    # --- A. Active Triggers (Metallic / CRT Rails) ------------------------
    "melee_hit": (
        "active_trigger",
        "Melee Hit",
        "Copper",
        "#B87333",
        "proc_events.on_hit with melee attack_type.",
    ),
    "heavy_attack": (
        "active_trigger",
        "Heavy Attack",
        "Burnished Bronze",
        "#A97142",
        "Heavy melee attack (charged) hits, kills, or wind-up.",
    ),
    "melee_kill": (
        "active_trigger",
        "Melee Kill",
        "Crimson Steel",
        "#9E2B35",
        "proc_events.on_kill with melee damage.",
    ),
    "ranged_hit": (
        "active_trigger",
        "Ranged Hit",
        "Rose Titanium",
        "#C98C9A",
        "proc_events.on_hit with ranged attack_type.",
    ),
    "ranged_kill": (
        "active_trigger",
        "Ranged Kill",
        "Ruby Chrome",
        "#B3123F",
        "Ranged killing blow (DoT ticks generally do not count as ranged).",
    ),
    "weakspot": (
        "active_trigger",
        "Weakspot",
        "Magenta Alloy",
        "#B0337F",
        "Weakspot hit or kill (melee and/or ranged).",
    ),
    "crit": (
        "active_trigger",
        "Critical Hit / Kill",
        "Gilded Brass",
        "#E0B038",
        "Critical strike hit or kill (melee and/or ranged).",
    ),
    "elite_special_kill": (
        "active_trigger",
        "Elite / Specialist / Boss",
        "Crimson Titanium",
        "#C43A50",
        "Hitting or killing Elites, Specialists, Monstrosities, or Captains.",
    ),
    "block": (
        "active_trigger",
        "Block",
        "Teal Steel",
        "#3F8A8C",
        "proc_events.on_block (melee blocks and shield-blocked gunfire).",
    ),
    "stagger_push": (
        "active_trigger",
        "Stagger / Push",
        "Brass Gold",
        "#C9A43A",
        "on_staggering_hit or weapon push — fires per enemy staggered.",
    ),
    "dodge": (
        "active_trigger",
        "Dodge",
        "Ice Chrome",
        "#A9C7D6",
        "Successful dodge, slide, or dodge-count window.",
    ),
    "sprint": (
        "active_trigger",
        "Sprint",
        "Aqua Steel",
        "#4FA3A8",
        "While sprinting or sliding.",
    ),
    "spend_stamina": (
        "active_trigger",
        "Spend Stamina",
        "Mint Bronze",
        "#7FA67A",
        "Spending Stamina (block, push, sprint, dodge, deadshot) or low/high stamina.",
    ),
    "reload_swap": (
        "active_trigger",
        "Reload / Weapon Swap",
        "Gunmetal Chrome",
        "#8B9BB0",
        "Reloading, emptying a clip, or swapping between melee and ranged weapons.",
    ),
    "combat_ability": (
        "active_trigger",
        "Combat Ability",
        "Anodized Indigo",
        "#4B4FB8",
        "Activating or sustaining your Combat Ability (F).",
    ),
    "blitz_grenade": (
        "active_trigger",
        "Blitz / Grenade",
        "Amber Steel",
        "#D4863B",
        "Using, hitting, or killing with your Blitz / Grenade ability (G).",
    ),
    "tag_ping": (
        "active_trigger",
        "Tag / Mark Enemy",
        "Cobalt Steel",
        "#3557A8",
        "Tagging/marking an enemy or hitting/killing a marked target.",
    ),

    # --- B. Reactive Triggers (Pastel Gloss / Plasma Caps) ----------------
    "damage_taken": (
        "reactive_trigger",
        "Damage Taken",
        "Pastel Coral Gloss",
        "#F4A28C",
        "proc_events.on_damage_taken / on_player_hit_received or toughness break.",
    ),
    "corruption_event": (
        "reactive_trigger",
        "Corruption Event",
        "Pastel Chartreuse Gloss",
        "#D8E88A",
        "Suffering, holding, or cleansing Corruption.",
    ),
    "revive_assist": (
        "reactive_trigger",
        "Revive / Assist",
        "Pastel Sky Gloss",
        "#9FD3F2",
        "Reviving, rescuing, or assisting a downed/disabled ally.",
    ),
    "health_pool": (
        "reactive_trigger",
        "Health Pool / Missing HP",
        "Pastel Rose Gloss",
        "#F2AFC4",
        "Scales with current HP, missing HP, or missing Wounds.",
    ),
    "target_burning": (
        "reactive_trigger",
        "Target Burning / DoT",
        "Pastel Peach-Gold Gloss",
        "#F6C99A",
        "Target afflicted by Burn, Bleed, Soulblaze, or similar DoT status.",
    ),
    "coherency": (
        "reactive_trigger",
        "Coherency",
        "Pastel Mint-Aqua Gloss",
        "#9FE3D2",
        "Allies within Coherency range (or Coherency aura active).",
    ),
    "always_on": (
        "reactive_trigger",
        "Always-On",
        "Pearl Silver Gloss",
        "#D9DDE3",
        "Permanent / passive stat (no trigger required).",
    ),

    # --- C. Active Effects (Neon Glow / Auspex Reticle) -------------------
    "burn": (
        "active_effect",
        "Burn",
        "Neon Flame Orange",
        "#FF7A1A",
        "Burn DoT stacks applied to enemies.",
    ),
    "bleed": (
        "active_effect",
        "Bleed",
        "Neon Blood Red",
        "#FF2D3D",
        "Bleed DoT stacks applied to enemies.",
    ),
    "electrocution": (
        "active_effect",
        "Electrocution",
        "Neon Electric Cyan",
        "#19E6FF",
        "Electrocution shock stun and DoT.",
    ),
    "brittleness": (
        "active_effect",
        "Brittleness",
        "Neon Acid Lime",
        "#A8FF2E",
        "rending_debuff on target: 2.5% armor reduction per stack, 16 max (40%), benefits whole team.",
    ),
    "taunt": (
        "active_effect",
        "Taunt",
        "Neon Hot Magenta",
        "#FF2FB4",
        "Forces enemies to target you (and often amplifies damage taken).",
    ),
    "stagger_suppress": (
        "active_effect",
        "Stagger / Suppression",
        "Neon Amber",
        "#FFB000",
        "Stagger, push, knockdown, or suppression applied to enemies.",
    ),
    "strength": (
        "active_effect",
        "Strength (Power)",
        "Neon Molten Red-Gold",
        "#FF6A3D",
        "power_level_modifier: scales damage + impact + cleave together.",
    ),
    "damage_bonus": (
        "active_effect",
        "Damage Bonus",
        "Neon Ruby",
        "#FF3366",
        "Additive damage-bucket bonuses (+X% Damage / Weakspot / Finesse / Backstab).",
    ),
    "crit_chance": (
        "active_effect",
        "Crit Chance & Damage",
        "Neon Solar Gold",
        "#FFE042",
        "Critical strike chance, guaranteed crits, and critical strike damage.",
    ),
    "attack_speed": (
        "active_effect",
        "Attack Speed",
        "Neon Volt-Cyan",
        "#3DF5FF",
        "stat_buffs.attack_speed / melee_attack_speed / ranged_attack_speed.",
    ),
    "rending": (
        "active_effect",
        "Rending",
        "Neon Ultraviolet",
        "#A64DFF",
        "Personal rending_multiplier (armor penetration).",
    ),
    "cleave_impact": (
        "active_effect",
        "Cleave & Impact",
        "Neon Sunburst",
        "#FFC83D",
        "Hit-mass cleave and impact (stagger strength) modifiers.",
    ),
    "ammo_reload": (
        "active_effect",
        "Ammo / Reload / Recoil",
        "Neon Brass",
        "#E3B65A",
        "Ammo reserve, clip refill, reload speed, recoil/sway/spread.",
    ),
    "mobility_utility": (
        "active_effect",
        "Move Speed / Stealth / Utility",
        "Neon Seafoam",
        "#4DFFC3",
        "Movement speed, sprint speed, dashes, stealth, smoke, threat reduction.",
    ),

    # --- D. Reactive Effects (Candy Sparkle / Radar Lock) -----------------
    "all_dr": (
        "reactive_effect",
        "All-Damage Resistance",
        "Candy Sapphire Sparkle",
        "#1F4FD8",
        "damage_taken_multiplier — reduces Toughness AND Health damage. Separate sources multiply: 1 − Π(1 − x).",
    ),
    "tdr": (
        "reactive_effect",
        "Toughness DR",
        "Candy Cyan Sparkle",
        "#18A8D8",
        "toughness_damage_taken_multiplier — multiplicative across sources.",
    ),
    "toughness_replenish": (
        "reactive_effect",
        "Toughness Replenishment",
        "Candy Emerald Sparkle",
        "#12A150",
        "Instant Toughness replenishment or Toughness regeneration over time.",
    ),
    "yellow_toughness": (
        "reactive_effect",
        "Yellow Toughness",
        "Candy Imperial Gold Sparkle",
        "#E8B10E",
        "Bonus Toughness above maximum (overshield).",
    ),
    "health_heal": (
        "reactive_effect",
        "Health Restore",
        "Candy Honey-Amber Sparkle",
        "#E08F1A",
        "Direct Health restoration or Health regeneration.",
    ),
    "max_stats": (
        "reactive_effect",
        "Max HP / Toughness / Stamina",
        "Candy Silver-Jade Sparkle",
        "#5AD4B4",
        "Flat or percentage increases to Max Health, Max Toughness, or Max Stamina.",
    ),
    "unkillable": (
        "reactive_effect",
        "Unkillable / Death Resist",
        "Candy Pearl-Gold Sparkle",
        "#E9D27A",
        "keywords.unkillable / resist_death / cheat-death trigger.",
    ),
    "immunities": (
        "reactive_effect",
        "Immunities (Stun/Suppress/Slow)",
        "Candy Ice-Blue Sparkle",
        "#7CC4F2",
        "stun_immune, suppression_immune, uninterruptible, slow resistance.",
    ),
    "corruption_defense": (
        "reactive_effect",
        "Corruption Resist & Cleanse",
        "Candy Jade-Mint Sparkle",
        "#2FBF8F",
        "Corruption resistance and Corruption healing / cleansing.",
    ),
    "block_stamina": (
        "reactive_effect",
        "Block / Stamina / Dodge",
        "Candy Teal Sparkle",
        "#1A9C9C",
        "Block cost reduction, stamina regen/restore, extra dodges, sprint cost.",
    ),
    "cooldown_reduction": (
        "reactive_effect",
        "Ability CDR / Blitz Regen",
        "Candy Amethyst Sparkle",
        "#8A3FD1",
        "Combat Ability cooldown reduction, extra charges, and Blitz/Grenade regen.",
    ),
    "team_utility": (
        "reactive_effect",
        "Team Utility / Coherency / Wounds",
        "Candy Rose-Gold Sparkle",
        "#E2848A",
        "Team-wide aura sharing, revive speed, coherency radius, +Wounds, ally buffs.",
    ),
}

# Stat aggregation mode per effect keyword (Build Summary max-stat).
SHARED_MULTIPLICATIVE: set[str] = {"all_dr", "tdr"}

# Effect -> Trigger feed relationships (used for node-hover synergy partners).
SHARED_EFFECT_FEEDS_TRIGGER: dict[str, list[str]] = {
    "burn": ["target_burning"],
    "bleed": ["target_burning", "melee_kill"],
    "electrocution": ["melee_kill", "stagger_push"],
    "stagger_suppress": ["stagger_push"],
    "cleave_impact": ["stagger_push", "melee_hit"],
    "attack_speed": ["melee_hit", "ranged_hit", "heavy_attack"],
    "strength": ["melee_kill", "ranged_kill", "elite_special_kill"],
    "damage_bonus": ["melee_kill", "ranged_kill", "elite_special_kill"],
    "crit_chance": ["crit", "melee_kill", "ranged_kill"],
    "rending": ["melee_kill", "ranged_kill", "elite_special_kill"],
    "brittleness": ["melee_kill", "ranged_kill", "elite_special_kill"],
    "ammo_reload": ["ranged_hit", "ranged_kill", "reload_swap"],
    "block_stamina": ["block", "dodge", "spend_stamina"],
    "cooldown_reduction": ["combat_ability", "blitz_grenade"],
    "taunt": ["damage_taken"],
    "corruption_defense": ["corruption_event"],
    "team_utility": ["coherency", "revive_assist"],
    "mobility_utility": ["sprint", "dodge"],
    "max_stats": ["health_pool", "spend_stamina"],
}

SHARED_KEYWORD_CAVEATS: dict[str, list[str]] = {
    "all_dr": [
        "Separate damage_taken_multiplier sources combine multiplicatively: 1 − Π(1 − x).",
    ],
    "tdr": [
        "Separate toughness_damage_taken_multiplier sources combine multiplicatively: 1 − Π(1 − x).",
    ],
}
