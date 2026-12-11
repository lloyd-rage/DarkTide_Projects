"""
Sanctuary Vault — Phase 1 data compiler.

Compiles the Patch 1.14.1 master node DB (`novitiate_master_db.json`) and the
code-verified `novitiate_codex/` chapters into a single, clean, 102-node
`src/data/dauntless_vault.json` consumed by the React app.

Every Trigger -> Effect pair below is HAND-AUDITED against the in-game tooltip
(`en_desc`) and the codex "Actual Code" notes (no regex heuristics). The 5 known
prototype-tagger gaps from the build plan are fixed explicitly (see FIX tags).

Usage (PowerShell):  python scripts\\compile_vault.py
"""
from __future__ import annotations

import json
import re
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent  # sanctuary_vault/
MASTER_DB = Path(
    r"C:\Users\fuzzi\.gemini\antigravity\brain\cb339920-6311-467b-8351-0695d92eeb77\scratch\novitiate_master_db.json"
)
CODEX_DIR = ROOT.parent / "novitiate_codex"
OUT = ROOT / "src" / "data" / "dauntless_vault.json"
PATCH = "1.14.1"

# ---------------------------------------------------------------------------
# 1. Keyword taxonomy: 4 quadrants x 4 material finishes (UX_UI_SSOT.md §3)
# ---------------------------------------------------------------------------
QUADRANTS = {
    "active_trigger": {"label": "Active Triggers", "finish": "metallic", "side": "trigger",
                       "desc": "Deliberate combat / ability actions"},
    "reactive_trigger": {"label": "Reactive Triggers", "finish": "pastel_gloss", "side": "trigger",
                         "desc": "Incoming events, thresholds & ambient states"},
    "active_effect": {"label": "Active Effects", "finish": "neon_glow", "side": "effect",
                      "desc": "Offense, debuffs & proactive power"},
    "reactive_effect": {"label": "Reactive Effects", "finish": "candy_sparkle", "side": "effect",
                        "desc": "Mitigation, healing, immunities & Faith return"},
}

# id: (quadrant, label, material name, hex, code definition, stackMode)
KEYWORDS: dict[str, tuple] = {
    # --- A. Active Triggers (Metallic) -----------------------------------
    "melee_hit": ("active_trigger", "Melee Hit", "Copper", "#B87333", "proc_events.on_hit with on_melee_hit."),
    "heavy_attack": ("active_trigger", "Heavy Attack", "Burnished Bronze", "#A97142", "Heavy melee attack (charged) hits / wind-up."),
    "melee_kill": ("active_trigger", "Melee Kill", "Crimson Steel", "#9E2B35", "proc_events.on_kill with melee damage; also builds Auto-Chastise stacks."),
    "ranged_hit": ("active_trigger", "Ranged Hit", "Rose Titanium", "#C98C9A", "proc_events.on_hit with on_ranged_hit."),
    "ranged_kill": ("active_trigger", "Ranged Kill", "Ruby Chrome", "#B3123F", "Ranged killing blow (DoT ticks do not count as ranged)."),
    "weakspot": ("active_trigger", "Weakspot", "Magenta Alloy", "#B0337F", "Weakspot hit / kill (melee AND ranged unless stated)."),
    "block": ("active_trigger", "Block", "Teal Steel", "#3F8A8C", "proc_events.on_block (melee blocks and shield-blocked gunfire)."),
    "stagger_push": ("active_trigger", "Stagger / Push", "Brass Gold", "#C9A43A", "on_staggering_hit (melee, ranged or push) — fires per enemy staggered."),
    "dodge": ("active_trigger", "Dodge", "Ice Chrome", "#A9C7D6", "Successful dodge (incl. Swift Response dash, is_dodging = true)."),
    "sprint": ("active_trigger", "Sprint", "Aqua Steel", "#4FA3A8", "While sprinting."),
    "spend_stamina": ("active_trigger", "Spend Stamina", "Mint Bronze", "#7FA67A", "Each 1 Stamina spent (block, push, sprint, dodge)."),
    "act_of_faith": ("active_trigger", "Act of Faith", "Anodized Indigo", "#4B4FB8", "proc_events.on_ability_used — casting an equipped Act of Faith (F / G)."),
    "faith_spent_10": ("active_trigger", "≥10 Faith Spent", "Violet Brass", "#8E6BB0", "on_combat_ability_resource_consumed with actual_resource_consumed >= 10 (after Faith Cost Reduction!)."),
    "faith_spent_15": ("active_trigger", "≥15 Faith Spent", "Imperial Chrome", "#C0C6D4", "actual_resource_consumed >= 15 (Radiate threshold)."),
    "double_tag": ("active_trigger", "Double-Tag", "Cobalt Steel", "#3557A8", "Double-tagging an enemy (Accusing Oratory, costs 25 Faith)."),
    # --- B. Reactive Triggers (Pastel Gloss) ------------------------------
    "damage_taken": ("reactive_trigger", "Damage Taken", "Pastel Coral Gloss", "#F4A28C", "proc_events.on_damage_taken / on_player_hit_received."),
    "corruption_event": ("reactive_trigger", "Corruption Event", "Pastel Chartreuse Gloss", "#D8E88A", "Suffering or healing Corruption."),
    "revive_assist": ("reactive_trigger", "Revive / Assist", "Pastel Sky Gloss", "#9FD3F2", "proc_events.on_player_assist_done (NOT fired by Chirurgeon's force_assist)."),
    "health_pool": ("reactive_trigger", "Health Pool / Missing HP", "Pastel Rose Gloss", "#F2AFC4", "Scales with current or missing Health."),
    "faith_pool": ("reactive_trigger", "Faith Pool / Missing Faith", "Pastel Lavender Gloss", "#C7B6F0", "Scales with current or missing Faith."),
    "target_burning": ("reactive_trigger", "Target Burning / Sanctified", "Pastel Peach-Gold Gloss", "#F6C99A", "Target has keywords.burning (Sanctification counts!) — some nodes hardcode holy/flamer_assault."),
    "coherency": ("reactive_trigger", "Coherency", "Pastel Mint-Aqua Gloss", "#9FE3D2", "Allies within Coherency range."),
    "always_on": ("reactive_trigger", "Always-On", "Pearl Silver Gloss", "#D9DDE3", "Permanent / passive stat (no trigger required)."),
    # --- C. Active Effects (Neon / Glow) ---------------------------------
    "sanctification": ("active_effect", "Sanctification", "Neon Holy Gold", "#FFD23F", "templates.holy: 20-stack cap, 1 stack = 1s, 2.5% current HP/s clamped at 200 power; carries keywords.burning."),
    "burn": ("active_effect", "Burn", "Neon Flame Orange", "#FF7A1A", "Standard flamer_assault Burn DoT."),
    "bleed": ("active_effect", "Bleed", "Neon Blood Red", "#FF2D3D", "Bleed DoT stacks."),
    "electrocution": ("active_effect", "Electrocution", "Neon Electric Cyan", "#19E6FF", "Sticky shock stagger (dauntless_whip_electrocution, 2s)."),
    "brittleness": ("active_effect", "Brittleness", "Neon Acid Lime", "#A8FF2E", "rending_debuff: 2.5% armor reduction per stack, 16 max (40%)."),
    "taunt": ("active_effect", "Taunt", "Neon Hot Magenta", "#FF2FB4", "Forces enemies to target you."),
    "stagger_suppress": ("active_effect", "Stagger / Suppression", "Neon Amber", "#FFB000", "Stagger, push or suppression applied to enemies."),
    "strength": ("active_effect", "Strength (Power)", "Neon Molten Red-Gold", "#FF6A3D", "power_level_modifier: damage + impact + cleave."),
    "damage_bonus": ("active_effect", "Damage Bonus", "Neon Ruby", "#FF3366", "Additive damage-bucket bonuses (+X% Damage)."),
    "attack_speed": ("active_effect", "Attack Speed", "Neon Volt-Cyan", "#3DF5FF", "stat_buffs.attack_speed (melee + ranged unless stated)."),
    "rending": ("active_effect", "Rending", "Neon Ultraviolet", "#A64DFF", "melee_rending_multiplier (armor penetration)."),
    "cleave_impact": ("active_effect", "Cleave & Impact", "Neon Sunburst", "#FFC83D", "Hit-mass cleave and impact (stagger strength) modifiers."),
    "ammo_reload": ("active_effect", "Ammo / Reload", "Neon Brass", "#E3B65A", "Ammo reserve, clip refill and reload speed."),
    "mobility_utility": ("active_effect", "Move Speed / Smoke / Fire Clear", "Neon Seafoam", "#4DFFC3", "Movement speed, dashes, LoS smoke, fire extinguish."),
    # --- D. Reactive Effects (Sparkly / Candy Paint) ---------------------
    "all_dr": ("reactive_effect", "All-Damage Resistance", "Candy Sapphire Sparkle", "#1F4FD8", "Stage 1 damage_taken_multiplier — reduces Toughness AND Health damage. Separate sources multiply: 1 − Π(1 − x)."),
    "tdr": ("reactive_effect", "Toughness DR", "Candy Cyan Sparkle", "#18A8D8", "Stage 2 toughness_damage_taken_multiplier — multiplicative across sources."),
    "toughness_replenish": ("reactive_effect", "Toughness Replenishment", "Candy Emerald Sparkle", "#12A150", "Toughness.replenish_percentage / regen over time."),
    "yellow_toughness": ("reactive_effect", "Yellow Toughness", "Candy Imperial Gold Sparkle", "#E8B10E", "Bonus toughness above maximum (overshield)."),
    "gilded_health": ("reactive_effect", "Gilded Health", "Candy Honey-Amber Sparkle", "#E08F1A", "golden_health: 100 cap, 10s grace, then −2/s."),
    "hit_cap_absorb": ("reactive_effect", "Hit Cap / Faith Absorption", "Candy Prism Sparkle", "#B06CE0", "Stage 3 Faith absorption (Auto-Chastise) & Stage 4 per-hit Health cap."),
    "unkillable": ("reactive_effect", "Unkillable / Death Resist", "Candy Pearl-Gold Sparkle", "#E9D27A", "keywords.unkillable / resist_death."),
    "immunities": ("reactive_effect", "Immunities (Stun/Suppress/Disable)", "Candy Ice-Blue Sparkle", "#7CC4F2", "stun_immune, suppression_immune, undisableable, uninterruptible."),
    "corruption_defense": ("reactive_effect", "Corruption Resist & Cleanse", "Candy Jade-Mint Sparkle", "#2FBF8F", "Corruption resistance and reduce_permanent_damage cleanses."),
    "block_stamina": ("reactive_effect", "Block / Stamina / +1 Dodge", "Candy Teal Sparkle", "#1A9C9C", "Block cost, stamina regen/restore, extra dodges."),
    "faith_economy": ("reactive_effect", "Faith Regen / Cap / Cost", "Candy Amethyst Sparkle", "#8A3FD1", "Faith max, regen modifiers, flat restores, cost reduction."),
    "team_utility": ("reactive_effect", "Team CDR / Revive / Coherency / +1 Wound", "Candy Rose-Gold Sparkle", "#E2848A", "Team-wide utility: CDR, revive, coherency, wounds, ally sharing."),
}

# Stat aggregation mode per effect keyword (Build Summary max-stat).
MULTIPLICATIVE = {"all_dr", "tdr"}  # True Multiplicative Max: 1 - Π(1 - x)

# Keyword-level Lua caveats surfaced in the directory / tooltips.
KEYWORD_CAVEATS = {
    "sanctification": [
        "Sanctification carries buff_keywords.burning — it activates every +Damage/Rending vs Burning bonus.",
        "Stacks only extend duration (20 max); damage clamps at 200 power (≥ 8,000 enemy HP).",
    ],
    "target_burning": [
        "Sanctified Restoration & Revitalising Aura hardcode holy / flamer_assault: Melta Burn and Soulblaze do NOT count.",
        "Sanctified Protection & Divine Weapon properly check keywords.burning.",
    ],
    "hit_cap_absorb": [
        "Faith Cost Reduction (Pious Mantra, Miraculous Resilience) shrinks Auto-Chastise HP absorption by 15–32% (damage_taken_calculation.lua:43).",
    ],
    "faith_spent_10": [
        "Thresholds use actual Faith consumed: −15% cost turns a 10-Faith block into 8.5 Faith (no proc).",
    ],
    "faith_spent_15": [
        "Stakethrower Bless (15) drops to 12.75 with Miraculous Resilience — no Radiate.",
    ],
    "revive_assist": [
        "Chirurgeon's Tools instant-revive (force_assist) skips on_ally_assist_done — Unkillable does not proc.",
    ],
    "all_dr": [
        "Accusing Oratory's −25% vs Taunted is an additive multiplier on enemy damage, not damage_taken_multiplier.",
    ],
}

# Effect -> Trigger feed relationships (used for node-hover synergy partners).
EFFECT_FEEDS_TRIGGER = {
    "sanctification": ["target_burning"],
    "burn": ["target_burning"],
    "stagger_suppress": ["stagger_push"],
    "cleave_impact": ["stagger_push", "melee_hit"],
    "attack_speed": ["melee_hit", "ranged_hit", "heavy_attack"],
    "strength": ["melee_kill", "ranged_kill"],
    "damage_bonus": ["melee_kill", "ranged_kill"],
    "rending": ["melee_kill"],
    "brittleness": ["melee_kill", "ranged_kill"],
    "bleed": ["melee_kill"],
    "electrocution": ["melee_kill"],
    "ammo_reload": ["ranged_hit", "ranged_kill"],
    "block_stamina": ["block", "dodge", "spend_stamina"],
    "faith_economy": ["faith_pool", "act_of_faith", "faith_spent_10", "faith_spent_15"],
    "taunt": ["damage_taken"],
    "corruption_defense": ["corruption_event"],
    "team_utility": ["coherency", "revive_assist"],
    "hit_cap_absorb": ["faith_spent_10"],
    "mobility_utility": ["sprint", "dodge"],
}

# ---------------------------------------------------------------------------
# 2. Hand-audited Trigger -> Effect pairs per talent.
#    (trigger, effect, condition, value, unit)   value=None -> qualitative
# ---------------------------------------------------------------------------
P = tuple
PAIRS: dict[str, list[P]] = {
    # ---- Upper Wheel: Acts of Faith ------------------------------------
    "dauntless_ability_whip": [
        ("act_of_faith", "stagger_suppress", "Lash staggers every enemy in a 113° / 6.25m cone (ignores shields).", None, None),
        ("act_of_faith", "electrocution", "All enemies hit are Electrocuted (shock range 10m > whip reach).", 2, "s"),
    ],
    "dauntless_ability_buff_drone": [
        ("act_of_faith", "stagger_suppress", "Sermon pulse every 2s in a 12.5m × 6m corridor; up to 9 pulses.", None, None),
    ],
    "dauntless_ability_prayer": [
        ("act_of_faith", "all_dr", "You + allies in 12.5m front arc take 75% less damage for 5s.", 75, "%"),
        ("act_of_faith", "unkillable", "Unkillable for 5s.", 5, "s"),
        ("act_of_faith", "immunities", "Undisableable (hounds, nets, grabs) for 5s.", None, None),
    ],
    "dauntless_ability_banner": [
        ("act_of_faith", "toughness_replenish", "10 Toughness every 1.2s in Icon LoS (30s).", 10, "flat"),
        ("act_of_faith", "yellow_toughness", "Excess Toughness becomes overshield, up to +100.", 100, "flat"),
    ],
    "dauntless_ability_holy_grenade": [
        ("act_of_faith", "sanctification", "Holy vapour smites 1 stack / 0.5s, vapour cap 10 stacks.", 10, "stacks"),
        ("act_of_faith", "stagger_suppress", "Blast suppresses enemies within 10m.", None, None),
        ("act_of_faith", "mobility_utility", "Instantly extinguishes ground fire (6m).", None, None),
    ],
    "dauntless_ability_syringe": [
        ("act_of_faith", "gilded_health", "Ally +100 Gilded Health, yourself +25.", 100, "flat"),
        ("act_of_faith", "team_utility", "Undocumented: instantly revives / un-nets / pulls up the target (force_assist).", None, None),
    ],
    # ---- Act Modifiers ---------------------------------------------------
    "dauntless_ability_syringe_dash": [
        ("act_of_faith", "mobility_utility", "Dash up to 21m to an out-of-range ally, phasing through enemies (counts as dodging).", None, None),
    ],
    "dauntless_ability_syringe_group_heal": [
        ("act_of_faith", "gilded_health", "Other allies within 5m of the target gain 25 Gilded Health.", 25, "flat"),
        ("act_of_faith", "team_utility", "Hidden: instantly AoE-revives downed/netted allies within 5m.", None, None),
    ],
    "dauntless_ability_syringe_cleanse": [
        ("act_of_faith", "corruption_defense", "Heals 40 Corruption over 8s on recipients (never yourself).", 40, "flat"),
    ],
    "dauntless_ability_holy_grenade_cleanse": [
        ("act_of_faith", "corruption_defense", "Allies touched by the vapour heal up to 25 Corruption over 20s.", 25, "flat"),
    ],
    "dauntless_ability_holy_grenade_condemning": [
        ("act_of_faith", "damage_bonus", "+100% blast damage vs Infested & Unyielding.", 100, "%"),
        ("act_of_faith", "stagger_suppress", "+75% blast stagger vs Infested & Unyielding.", 75, "%"),
    ],
    "dauntless_ability_holy_grenade_smoke": [
        ("act_of_faith", "mobility_utility", "Vapour blocks enemy line of sight (smoke).", None, None),
    ],
    "dauntless_ability_whip_replenish_toughness": [
        ("act_of_faith", "toughness_replenish", "5% Toughness per enemy hit by the whip, up to 25%.", 25, "%"),
    ],
    "dauntless_ability_whip_allies": [
        ("act_of_faith", "attack_speed", "Allies hit: +5% Attack Speed per stack (3 stacks, allies only).", 15, "%"),
        ("act_of_faith", "block_stamina", "Allies hit: +10% Stamina Regen per stack.", 30, "%"),
        ("act_of_faith", "immunities", "Allies hit: Stun & Suppression immune for 10s.", None, None),
    ],
    "dauntless_ability_buff_drone_suppression": [
        ("act_of_faith", "stagger_suppress", "Every pulse suppresses all enemies in a 360° 12.5m radius.", None, None),
    ],
    "dauntless_ability_buff_drone_holy": [
        ("act_of_faith", "sanctification", "Every pulse smites 2 stacks of Sanctification.", 2, "stacks"),
    ],
    "dauntless_ability_buff_drone_brittleness": [
        ("act_of_faith", "brittleness", "4 Brittleness stacks per pulse on Elites (16 max = 40%).", 40, "%"),
    ],
    "dauntless_ability_banner_vs_monsters": [
        ("act_of_faith", "damage_bonus", "Monstrosities & Captains in Icon LoS take +15% (+30% within 10m).", 30, "%"),
    ],
    "dauntless_ability_banner_shout": [
        ("act_of_faith", "sanctification", "Placing the Icon smites 5 stacks in 5m.", 5, "stacks"),
        ("act_of_faith", "stagger_suppress", "Placing the Icon heavily staggers nearby enemies.", None, None),
    ],
    "dauntless_ability_banner_faith_return": [
        ("damage_taken", "faith_economy", "Any operative takes Health damage while the Icon is active: +50% Faith Regen 12s.", 50, "%"),
    ],
    "dauntless_ability_empowering_prayer": [
        ("act_of_faith", "stagger_suppress", "Stagger burst around every protected operative.", None, None),
        ("act_of_faith", "mobility_utility", "+20% Movement Speed for 10s.", 20, "%"),
        ("act_of_faith", "immunities", "Stun & Suppression immunity for 10s.", None, None),
    ],
    "dauntless_ability_prayer_bubble": [
        ("damage_taken", "faith_economy", "Hits on YOU under Shield of Aversion regenerate 1% Faith, up to 30% (ally hits restore 0 — bug).", 30, "%"),
    ],
    "dauntless_ability_prayer_holy": [
        ("act_of_faith", "sanctification", "During Shield of Aversion (+5s) every hit by protected operatives smites 2 stacks.", 2, "stacks"),
    ],
    "dauntless_ability_whip_focused_attacks": [
        ("act_of_faith", "bleed", "Enemies hit receive 6 Bleed stacks (replaces Electrocution).", 6, "stacks"),
        ("act_of_faith", "damage_bonus", "Narrow 36° cone: Attack 75 → 125.", 67, "%"),
        ("act_of_faith", "stagger_suppress", "Impact 75 → 150.", 100, "%"),
    ],
    "dauntless_ability_whip_holy_debuff": [
        ("act_of_faith", "sanctification", "Enemies hit receive 8 stacks (replaces Electrocution).", 8, "stacks"),
    ],
    # ---- Left Branch -----------------------------------------------------
    "dauntless_passive_toughness_share": [
        ("coherency", "toughness_replenish", "1% Toughness/s per ally in Coherency (3% max); ignores combat suppression.", 3, "%"),
        ("coherency", "team_utility", "Allies in Coherency restore 50% of your benefit.", None, None),
    ],
    "dauntless_passive_weakspot_toughness": [
        ("weakspot", "toughness_replenish", "Weakspot kill (melee OR ranged) restores 5% Toughness.", 5, "%"),
        ("weakspot", "tdr", "Weakspot kill grants 15% TDR for 8s.", 15, "%"),
    ],
    "dauntless_passive_ranged_kills_restore_toughness_over_time": [
        ("ranged_kill", "toughness_replenish", "15% Toughness over 3s (refreshes, does not stack).", 15, "%"),
    ],
    "dauntless_passive_increased_weakspot_damage": [
        ("weakspot", "damage_bonus", "+25% Weakspot Damage (melee & ranged, finesse portion only).", 25, "%"),
    ],
    "dauntless_passive_ranged_dmg_on_elite_kill": [
        ("ranged_kill", "damage_bonus", "Ranged Elite/Specialist kill: +15% Ranged Damage for 6s.", 15, "%"),
    ],
    "dauntless_passive_elite_and_special_ranged_kills_increase_ability_resource_restored": [
        ("ranged_kill", "faith_economy", "Ranged Elite/Specialist kill: +50% Faith Regen for 5s.", 50, "%"),
    ],
    "dauntless_passive_strength_on_ability_used": [
        ("act_of_faith", "strength", "+10% Strength for 10s on Act of Faith.", 10, "%"),
    ],
    "dauntless_passive_sanctification_toughness": [
        ("target_burning", "toughness_replenish", "1.5% Toughness/s per Sanctified/Burning enemy within 12.5m (7.5% max).", 7.5, "%"),
    ],
    "dauntless_keystone_spell_slinger": [
        ("act_of_faith", "strength", "F → Attack Mode: you + Coherency +10% Strength (infinite duration).", 10, "%"),
        ("act_of_faith", "tdr", "G → Defence Mode: you + Coherency 15% TDR.", 15, "%"),
        ("act_of_faith", "block_stamina", "G → Defence Mode: +20% Stamina Regen.", 20, "%"),
    ],
    "dauntless_keystone_spell_slinger_extra_ability_resource": [
        ("always_on", "faith_economy", "+50 Max Faith.", 50, "flat"),
    ],
    "dauntless_keystone_spell_slinger_improved_attack_mode": [
        ("act_of_faith", "damage_bonus", "Attack Mode: +15% Damage vs Captains & Monstrosities (team).", 15, "%"),
        ("act_of_faith", "all_dr", "Defence Mode: −33% damage taken from Captains & Monstrosities (team).", 33, "%"),
    ],
    "dauntless_keystone_spell_slinger_lingering_modes": [
        ("act_of_faith", "team_utility", "Mode auras linger 10s after switching (Attack + Defence uptime).", None, None),
    ],
    "dauntless_keystone_spell_slinger_empowered_modes": [
        ("act_of_faith", "strength", "Repeat F: Attack Mode doubled to +20% team Strength for 10s.", 10, "%"),
        ("act_of_faith", "tdr", "Repeat G: Defence Mode TDR 0.85 × 0.85 (27.75%) for 10s.", 15, "%"),
    ],
    "dauntless_keystone_spell_slinger_shout_on_trigger": [
        ("act_of_faith", "stagger_suppress", "Switching mode shouts a 5m stagger (5s internal cooldown).", None, None),
    ],
    "dauntless_keystone_spell_slinger_tranquility_mode": [
        ("act_of_faith", "faith_economy", "Repeat Act → Tranquility Mode: +15% Faith Regen (team).", 15, "%"),
        ("act_of_faith", "team_utility", "Allied ability recharge ×1.15 (≈13% CDR).", 13, "%"),
    ],
    "dauntless_passive_ally_ranged_on_ability": [
        ("act_of_faith", "damage_bonus", "+15% Damage (ALL damage, not just ranged) for you + Coherency, 10s.", 15, "%"),
        ("act_of_faith", "mobility_utility", "+5% Movement Speed for 10s.", 5, "%"),
    ],
    "dauntless_passive_increased_ammo_reserve": [
        ("always_on", "ammo_reload", "+25% Ammo Reserve.", 25, "%"),
    ],
    "dauntless_passive_cleave_ranged_reload": [
        ("always_on", "cleave_impact", "+25% Ranged Cleave.", 25, "%"),
        ("ranged_hit", "ammo_reload", "Hitting 2+ targets with one shot: +5% Reload Speed (5 stacks).", 25, "%"),
    ],
    "dauntless_passive_ranged_specials_and_elite_kills_give_tdr": [
        ("ranged_kill", "tdr", "Ranged Elite/Specialist kill: +1% TDR, 20 stacks (reset on knockdown).", 20, "%"),
    ],
    "dauntless_passive_ranged_holy_debuff": [
        ("faith_spent_10", "sanctification", "Spending ≥10 Faith blesses your gun for 8s.", None, None),
        ("ranged_hit", "sanctification", "While blessed, close-range hits smite 1–4 stacks (12 max).", 12, "stacks"),
    ],
    "dauntless_keystone_increased_ability_resource": [
        ("always_on", "faith_economy", "+50 Max Faith.", 50, "flat"),
    ],
    "dauntless_passive_monster_faith": [  # FIX: "faith generation" -> faith_economy
        ("melee_hit", "faith_economy", "Hits on Elites/Monstrosities/Captains: +35% Faith generation 8s (works on melee).", 35, "%"),
        ("ranged_hit", "faith_economy", "Ranged hits on Elites/Monstrosities/Captains also proc.", 35, "%"),
    ],
    "dauntless_passive_suppression_immune": [
        ("always_on", "immunities", "Permanent Suppression Immunity.", None, None),
        ("damage_taken", "tdr", "On taking Ranged Damage: 15% TDR for 8s.", 15, "%"),
    ],
    "dauntless_passive_ranged_damage_on_elites_monsters_captains": [
        ("always_on", "damage_bonus", "+20% Ranged Damage vs Elites, Captains & Monstrosities.", 20, "%"),
    ],
    "dauntless_passive_ranged_damage_for_current_health": [
        ("health_pool", "damage_bonus", "+2% Ranged Damage per 10 current HP — caps at 100 HP (+20%).", 20, "%"),
    ],
    # ---- Middle Branch ---------------------------------------------------
    "dauntless_passive_allies_get_toughness_replenishment_and_corruption_resistance": [
        ("coherency", "toughness_replenish", "You + Coherency: +20% Toughness Replenishment (does not stack).", 20, "%"),
        ("coherency", "corruption_defense", "You + Coherency: +20% Corruption Resistance.", 20, "%"),
    ],
    "dauntless_passive_spent_stamina_replenish_toughness": [
        ("spend_stamina", "toughness_replenish", "Each 1 Stamina spent: 10% Toughness over 3s.", 10, "%"),
    ],
    "dauntless_passive_toughness_sharing": [
        ("always_on", "toughness_replenish", "+15% Toughness Replenishment.", 15, "%"),
        ("coherency", "team_utility", "Allies in Coherency replenish 25% of Toughness you replenish.", 25, "%"),
    ],
    "dauntless_passive_coherency_radius_increase": [
        ("always_on", "team_utility", "+20% Revive Speed and +50% Coherency radius.", 50, "%"),
    ],
    "dauntless_passive_windup_is_uninterruptible": [
        ("heavy_attack", "immunities", "Uninterruptible while charging Heavy Attacks.", None, None),
        ("heavy_attack", "mobility_utility", "−100% Heavy Attack movement penalty.", None, None),
    ],
    "dauntless_passive_damage_vs_close_targets": [
        ("always_on", "damage_bonus", "+15% Ranged / +10% Melee Damage vs targets within 12.5m.", 15, "%"),
    ],
    "dauntless_passive_toughness_boost": [  # FIX: allow toughness_replenish alongside TDR
        ("faith_pool", "tdr", "7.5% → 15% TDR based on current Faith.", 15, "%"),
        ("faith_spent_10", "toughness_replenish", "Spending ≥10 Faith at once: 15% Toughness over 5s.", 15, "%"),
    ],
    "dauntless_passive_sanctification_melee_hits": [
        ("melee_hit", "sanctification", "Melee attacks smite 1 stack (2 on the first enemy hit).", 2, "stacks"),
    ],
    "dauntless_keystone_radiance": [
        ("stagger_push", "all_dr", "Each staggered enemy: +1 Radiance (1% DR, 25 stacks, 8s).", 25, "%"),
        ("block", "all_dr", "Blocks also grant Radiance.", 25, "%"),
        ("stagger_push", "faith_economy", "Radiance: +1.5% Faith Regen per stack (+37.5%).", 37.5, "%"),
        ("faith_spent_15", "stagger_suppress", "At 25 stacks, spending ≥15 Faith Radiates: 8m push.", None, None),
        ("faith_spent_15", "cleave_impact", "Radiate: +50% Impact, +50% Melee & (hidden) Ranged Cleave for 8s.", 50, "%"),
    ],
    "dauntless_keystone_radiance_holy": [
        ("faith_spent_15", "sanctification", "Radiating smites 1 + 1 per 10 Faith spent within 12.5m (11 max @ 100 Faith).", 11, "stacks"),
    ],
    "dauntless_keystone_radiance_damage_vs_burn_holy": [  # FIX: target_burning trigger, not sanctification effect
        ("target_burning", "damage_bonus", "+10% Damage vs Burning/Sanctified, +0.5% per Radiance stack (+22.5%).", 22.5, "%"),
    ],
    "dauntless_keystone_radiance_burn": [
        ("faith_spent_15", "burn", "Radiating applies 2 Burn stacks within 12.5m.", 2, "stacks"),
        ("faith_spent_15", "cleave_impact", "+100% Impact on the Radiate push.", 100, "%"),
    ],
    "dauntless_keystone_radiance_stamina_toughness_on_kill": [  # FIX: target_burning trigger
        ("target_burning", "toughness_replenish", "Killing a Burning/Sanctified enemy: 5% Toughness (2.5% to Coherency).", 5, "%"),
        ("target_burning", "block_stamina", "…and 10% Stamina (5% to Coherency).", 10, "%"),
    ],
    "dauntless_keystone_radiance_linger": [
        ("faith_spent_15", "all_dr", "After Radiating, 25% DR lingers 8s as a separate buff (stacks to 43.75%).", 25, "%"),
        ("faith_spent_15", "faith_economy", "…and +37.5% Faith Regen lingers 8s.", 37.5, "%"),
    ],
    "dauntless_keystone_radiance_attack_speed": [
        ("faith_spent_15", "attack_speed", "Radiating grants +10% Attack Speed for 8s.", 10, "%"),
    ],
    "dauntless_passive_stacking_block_cost_reduction": [
        ("block", "block_stamina", "5 stacks of −10% Block Cost (multiplicative, −40.95% max).", 41, "%"),
        ("block", "toughness_replenish", "Hidden: EVERY block restores 5% Toughness, even at 0 stacks.", 5, "%"),
    ],
    "dauntless_passive_wound_bonus": [
        ("always_on", "team_utility", "+1 Wound.", 1, "flat"),
        ("always_on", "all_dr", "2.5% DR per Max Wound (10% at 4 wounds).", 10, "%"),
    ],
    "dauntless_passive_sanctification_toughness_damage_taken": [
        ("damage_taken", "toughness_replenish", "Taking damage: 15% Toughness over 5s.", 15, "%"),
        ("damage_taken", "sanctification", "…and smites the attacker with 3 stacks.", 3, "stacks"),
    ],
    "dauntless_passive_block_unblockables_with_ability_resource": [
        ("block", "block_stamina", "Block unblockable melee for 10 Faith at −50% Block Cost.", 50, "%"),
        ("always_on", "hit_cap_absorb", "Health damage taken per hit limited to 75 (Stage 4).", 75, "flat"),
    ],
    "dauntless_passive_sanctification_defense": [
        ("target_burning", "tdr", "3% TDR per Sanctified/Burning enemy within 12.5m (15% max).", 15, "%"),
    ],
    "dauntless_passive_double_tag_taunt": [
        ("double_tag", "taunt", "Double-tag (25 Faith): Taunt for 15s.", 15, "s"),
        ("double_tag", "stagger_suppress", "…and Staggers the target.", None, None),
        ("double_tag", "all_dr", "Take 25% less damage from Taunted enemies (additive multiplier).", 25, "%"),
    ],
    "dauntless_passive_power_level_and_damage_reduction_on_corruption_heal": [
        ("corruption_event", "all_dr", "Suffering Corruption: +10% DR for 10s.", 10, "%"),
        ("corruption_event", "strength", "Healing Corruption: +10% Strength for 10s.", 10, "%"),
    ],
    "dauntless_passive_corruption_heal_on_interval": [
        ("always_on", "corruption_defense", "Every 10s heal Corruption equal to total Wounds (costs 5 Faith).", None, None),
    ],
    "dauntless_passive_unkillable_revive": [
        ("revive_assist", "unkillable", "You or a Coherency ally revived: target Unkillable for 6s.", 6, "s"),
        ("revive_assist", "faith_economy", "…and you restore 25 Faith.", 25, "flat"),
    ],
    "dauntless_passive_reduced_damage_taken_based_on_current_ability_resource": [  # FIX: all_dr
        ("faith_pool", "all_dr", "2% DR per 10 current Faith — caps at 100 Faith (20%).", 20, "%"),
    ],
    # ---- Right Branch ----------------------------------------------------
    "dauntless_passive_toughness_on_hit": [  # FIX: melee_hit + ranged_hit (not always_on)
        ("melee_hit", "toughness_replenish", "Hits restore 4% Toughness (−1% per sequential target, 10% max/swing).", 10, "%"),
        ("ranged_hit", "toughness_replenish", "Works on ranged hits too.", 10, "%"),
    ],
    "dauntless_passive_melee_hits_dmg": [
        ("melee_hit", "damage_bonus", "+3% Melee Damage per hit, 5 stacks, 8s.", 15, "%"),
    ],
    "dauntless_passive_heavy_attacks_increases_heavy_attacks_damage": [
        ("heavy_attack", "strength", "+3% Heavy Attack Strength per heavy, 4 stacks, 5s.", 12, "%"),
    ],
    "dauntless_passive_damage_on_melee_multi_hit": [
        ("melee_hit", "damage_bonus", "Hitting 3+ enemies with one melee attack: +15% Damage 4s.", 15, "%"),
    ],
    "dauntless_passive_attack_speed_based_on_faith": [
        ("faith_pool", "attack_speed", "+2.5% Attack Speed per 10 current Faith — caps at 50 Faith (+12.5%).", 12.5, "%"),
    ],
    "dauntless_passive_ranged_defense_while_sprinting": [
        ("always_on", "mobility_utility", "+5% Sprint Speed.", 5, "%"),
        ("sprint", "all_dr", "While sprinting: 20% Ranged Damage Reduction.", 20, "%"),
    ],
    "dauntless_passive_melee_hits_give_impact": [
        ("melee_hit", "cleave_impact", "+5% Impact / +10% Cleave per melee hit, 5 stacks (25% / 50%).", 50, "%"),
    ],
    "dauntless_passive_melee_faith_scaling": [  # FIX: damage_bonus alongside all_dr
        ("faith_pool", "damage_bonus", "Up to +15% Damage based on current Faith.", 15, "%"),
        ("faith_pool", "all_dr", "Up to +15% DR based on missing Faith.", 15, "%"),
    ],
    "dauntless_passive_melee_kills_increase_ability_resource_restored": [
        ("melee_kill", "faith_economy", "+15% Faith Regen per melee kill, 3 stacks, 5s.", 45, "%"),
    ],
    "dauntless_keystone_auto_chastise": [
        ("damage_taken", "hit_cap_absorb", "25% of Health damage absorbed by Faith (0.5 Faith per HP).", 25, "%"),
        ("melee_kill", "strength", "+1% Melee Strength per melee kill (12 stacks).", 12, "%"),
        ("melee_kill", "mobility_utility", "+0.5% Movement Speed per stack (+6%).", 6, "%"),
    ],
    "dauntless_keystone_auto_chastise_abilities": [
        ("melee_kill", "faith_economy", "−1% Faith Cost per Auto-Chastise stack (−12% / −20%).", 12, "%"),
    ],
    "dauntless_keystone_auto_chastise_rending": [
        ("melee_kill", "rending", "+10% Melee Rending at ≥ 8 stacks.", 10, "%"),
    ],
    "dauntless_keystone_auto_chastise_damage_taken_faith": [
        ("melee_kill", "hit_cap_absorb", "+1% Faith absorption per stack (37% at 12, 45% at 20).", 12, "%"),
    ],
    "dauntless_keystone_auto_chastise_faith_gen": [
        ("melee_kill", "faith_economy", "+1.5% Faith Regen per stack (+18% at 12, +30% at 20).", 18, "%"),
    ],
    "dauntless_keystone_auto_chastise_toughness": [
        ("melee_kill", "toughness_replenish", "≥ 8 stacks: melee kills restore +5% Toughness.", 5, "%"),
        ("ranged_kill", "toughness_replenish", "≥ 8 stacks: ranged kills restore 5% Toughness.", 5, "%"),
    ],
    "dauntless_keystone_auto_chastise_no_abilities": [
        ("melee_kill", "strength", "≤ 1 Act of Faith: max stacks 12 → 20 (+8% Melee Strength).", 8, "%"),
        ("melee_kill", "mobility_utility", "…+4% Movement Speed.", 4, "%"),
    ],
    "dauntless_passive_melee_kills_reload_ammo": [
        ("melee_kill", "ammo_reload", "Melee kills reload ceil(10%) of clip from reserve.", 10, "%"),
    ],
    "dauntless_passive_stun_immunity": [
        ("always_on", "immunities", "Permanent Stun Immunity.", None, None),
        ("always_on", "tdr", "10% TDR.", 10, "%"),
    ],
    "dauntless_passive_aoe_push_and_attack_speed_on_resource_consumption": [
        ("faith_spent_10", "attack_speed", "Spending ≥10 Faith: +10% Attack Speed 6s.", 10, "%"),
        ("faith_spent_10", "mobility_utility", "…+5% Movement Speed 6s.", 5, "%"),
    ],
    "dauntless_passive_stamina_on_melee_kill": [
        ("melee_kill", "block_stamina", "First melee kill per swing restores 7.5% Stamina.", 7.5, "%"),
    ],
    "dauntless_passive_dodge_toughness": [
        ("always_on", "block_stamina", "+1 Effective Dodge.", 1, "flat"),
        ("dodge", "toughness_replenish", "Successful dodge: 10% Toughness over 3s.", 10, "%"),
    ],
    "dauntless_keystone_increased_ability_resource_regen_health_scaling": [
        ("health_pool", "faith_economy", "+25% (full HP) → +75% Faith Regen based on missing Health.", 75, "%"),
    ],
    "dauntless_passive_increased_melee_damage_on_first_target": [
        ("melee_hit", "damage_bonus", "+10% Melee Damage vs first enemy hit.", 10, "%"),
        ("heavy_attack", "damage_bonus", "Heavy attacks: +20% vs first enemy.", 20, "%"),
    ],
    "dauntless_passive_burn_on_melee_hit": [
        ("melee_hit", "burn", "Melee hits apply 1 Burn stack (12 max).", 12, "stacks"),
    ],
    "dauntless_passive_resist_death": [
        ("always_on", "faith_economy", "−15% Faith Cost.", 15, "%"),
        ("damage_taken", "unkillable", "Lethal damage: refill Faith, Unkillable while draining 10 Faith/s.", None, None),
    ],
    "dauntless_passive_rending_on_weakspot_hit": [
        ("weakspot", "rending", "Melee weakspot hit: +4% Melee Rending 4s, 3 stacks.", 12, "%"),
    ],
}

# Faith spent per use (feeds ≥10 / ≥15 thresholds & Act-of-Faith synergy).
FAITH_SPEND = {
    "dauntless_ability_whip": 20, "dauntless_ability_holy_grenade": 35, "dauntless_ability_buff_drone": 50,
    "dauntless_ability_prayer": 65, "dauntless_ability_syringe": 75, "dauntless_ability_banner": 100,
    "dauntless_passive_double_tag_taunt": 25, "dauntless_passive_block_unblockables_with_ability_resource": 10,
    "dauntless_passive_corruption_heal_on_interval": 5,
}

# Node-level Lua bug alerts & hidden mechanics (README §A/§B).
ALERTS: dict[str, list[dict]] = {
    "dauntless_ability_prayer": [{"level": "bug", "text": "Checks dot ≥ −0.1: allies in the 168.5° arc behind you get NOTHING. Face your team when casting. (action_dauntless_prayer.lua:116)"}],
    "dauntless_ability_prayer_bubble": [{"level": "bug", "text": "Personal proc_buff only — attacks on protected allies restore 0% Faith. (dauntless_buff_templates.lua:714)"}],
    "dauntless_ability_syringe": [
        {"level": "hidden", "text": "Injecting a downed / netted / ledge-hanging ally instantly revives them (force_assist, 50 Gilded HP)."},
        {"level": "bug", "text": "force_assist skips on_ally_assist_done — fails to proc Unkillable. (dauntless_syringe.lua:51)"},
    ],
    "dauntless_ability_syringe_cleanse": [{"level": "bug", "text": "on_target_hit_func skips player_unit — you never cleanse yourself. (dauntless_syringe.lua:103,125)"}],
    "dauntless_ability_syringe_group_heal": [{"level": "hidden", "text": "One injection can AoE-revive every downed ally within 5m of the target."}],
    "dauntless_keystone_auto_chastise": [{"level": "bug", "text": "Faith Cost Reduction shrinks actual HP absorption by 15–32%. Faith regen is disabled while your ranged weapon is wielded. (damage_taken_calculation.lua:43)"}],
    "dauntless_keystone_auto_chastise_abilities": [{"level": "bug", "text": "Shrinks Auto-Chastise HP absorption by 1% per stack and can push 10-Faith spends below the ≥10 threshold."}],
    "dauntless_passive_resist_death": [{"level": "bug", "text": "−15% cost shrinks Auto-Chastise absorption (0.85×) and drops 10/15-Faith spends below proc thresholds. Reaching 0 Faith always downs (or kills on last wound)."}],
    "dauntless_passive_burn_on_melee_hit": [{"level": "bug", "text": "owner_unit = template_context.player: Burn ticks don't scale with your buffs and DoT-only kills don't credit on_kill procs. (dauntless_buff_templates.lua:1746)"}],
    "dauntless_passive_sanctification_toughness": [{"level": "bug", "text": "Hardcodes holy / flamer_assault — Melta Burn and Soulblaze don't count. (dauntless_buff_templates.lua:1634)"}],
    "dauntless_keystone_radiance_stamina_toughness_on_kill": [{"level": "bug", "text": "Hardcodes holy / flamer_assault — Melta Burn and Soulblaze don't count. (dauntless_buff_templates.lua:1278)"}],
    "dauntless_ability_whip_holy_debuff": [{"level": "bug", "text": "Overwrites shocked_buff_template — strips the 2s Electrocution stun. (action_dauntless_whip.lua:106)"}],
    "dauntless_ability_whip_focused_attacks": [{"level": "bug", "text": "Overwrites shocked_buff_template — strips the 2s Electrocution stun. (action_dauntless_whip.lua:106)"}],
    "dauntless_ability_whip": [{"level": "bug", "text": "Dead-code 3m 360° point-blank check (action_dauntless_whip.lua:346)."}],
    "dauntless_passive_stacking_block_cost_reduction": [{"level": "hidden", "text": "Tooltip omits it: every block restores 5% Max Toughness, even at 0 stacks."}],
    "dauntless_keystone_radiance": [{"level": "hidden", "text": "Ranged staggers & pushes build Radiance; Radiate secretly grants +50% Ranged Cleave."}],
    "dauntless_keystone_radiance_linger": [{"level": "hidden", "text": "Separate buff: rebuilt Radiance stacks on top for up to 43.75% DR / +75% Faith Regen."}],
    "dauntless_passive_ranged_damage_for_current_health": [{"level": "hidden", "text": "Caps at 100 HP — full +20% anywhere between 100–200 HP."}],
    "dauntless_passive_attack_speed_based_on_faith": [{"level": "hidden", "text": "Global (melee + ranged); caps at 50 flat Faith."}],
    "dauntless_passive_reduced_damage_taken_based_on_current_ability_resource": [{"level": "hidden", "text": "Caps at 100 flat Faith — at 150–200 Max Faith, spending 50–100 loses 0% DR."}],
    "dauntless_keystone_increased_ability_resource_regen_health_scaling": [{"level": "hidden", "text": "+25% Faith Regen even at full HP; Corruption counts as missing HP."}],
    "dauntless_passive_toughness_on_hit": [{"level": "hidden", "text": "Works on melee AND ranged hits (up to 10% per swing or shot)."}],
    "dauntless_passive_weakspot_toughness": [{"level": "hidden", "text": "Procs on melee weakspot kills too."}],
    "dauntless_passive_ally_ranged_on_ability": [{"level": "hidden", "text": "Buffs ALL damage (+15%), not just ranged."}],
    "dauntless_passive_monster_faith": [{"level": "hidden", "text": "Procs on melee hits too."}],
    "dauntless_passive_double_tag_taunt": [{"level": "note", "text": "−25% vs Taunted is an additive multiplier on enemy damage (not damage_taken_multiplier). The 25-Faith cost fires ≥10 / ≥15 Faith triggers."}],
    "dauntless_keystone_spell_slinger": [{"level": "note", "text": "F always = Attack Mode, G = Defence Mode. The 1st Act allocated binds to F. With 1 Act you can never enter Defence Mode."}],
    "dauntless_keystone_auto_chastise_no_abilities": [{"level": "note", "text": "Requires 0 or 1 Act of Faith selected."}],
}

ACT_FAITH_MAX = 2

# ---------------------------------------------------------------------------
# 3. Codex parsing: attach verified per-node "Actual Code" notes
# ---------------------------------------------------------------------------

def norm(s: str) -> str:
    return re.sub(r"[^a-z0-9]", "", s.lower())


def parse_codex() -> dict[str, dict]:
    notes: dict[str, dict] = {}
    for f in sorted(CODEX_DIR.glob("0[2-5]_*.md")):
        lines = f.read_text(encoding="utf-8").splitlines()
        i = 0
        while i < len(lines):
            line = lines[i]
            m = re.match(r"^### (?:\[Node \d+\] (?:KEYSTONE: )?|Spoke \d+: )(.+?)(?: \(`.*)?$", line)
            if m:
                name = m.group(1).strip()
                body = []
                j = i + 1
                while j < len(lines) and not lines[j].startswith("### ") and not lines[j].startswith("## ") and lines[j].strip() != "---" and not lines[j].startswith("#### "):
                    body.append(lines[j])
                    j += 1
                text = "\n".join(body)
                # keep only the code-mechanics part
                k = re.search(r"\*\*(Actual Code|Exact Lua)[^\n]*\n", text)
                code = text[k.end():] if k else text
                notes[norm(name)] = {"source": f.name, "md": code.strip()}
                i = j
                continue
            # table rows: | ... | **Name**<br>`id` ... | ... | tooltip | code |
            if line.startswith("|") and "**" in line and "`dauntless_" in line:
                cells = [c.strip() for c in line.strip().strip("|").split("|")]
                for c in cells[:2]:
                    nm = re.match(r"\*\*(.+?)\*\*", c)
                    if nm and not re.fullmatch(r"\d+", nm.group(1)):
                        notes[norm(nm.group(1))] = {"source": f.name, "md": cells[-1].replace("<br>", "\n")}
                        break
            i += 1
    return notes


# ---------------------------------------------------------------------------
# 4. Compile
# ---------------------------------------------------------------------------

def main() -> int:
    db = json.loads(MASTER_DB.read_text(encoding="utf-8"))
    raw = db["nodes"]
    assert len(raw) == 102, f"expected 102 nodes, got {len(raw)}"
    w2i = {n["widget_name"]: i for i, n in enumerate(raw)}
    codex = parse_codex()

    xs = [n["x"] for n in raw]
    ys = [n["y"] for n in raw]
    minx, maxx, miny, maxy = min(xs), max(xs), min(ys), max(ys)

    errors: list[str] = []
    edges = set()
    nodes_out = []
    talent_to_idx = {}

    for i, n in enumerate(raw):
        t = n["talent"]
        if t:
            talent_to_idx[t] = i
        for rel in n["parents"] + n["children"]:
            j = w2i.get(rel)
            if j is not None and j != i:
                edges.add((min(i, j), max(i, j)))

        typ = n["type"]
        upper = typ in ("ability_choice", "ability_choice_modifier")
        branch = "root" if typ == "start" else ("upper" if upper else
                 ("left" if n["x"] < 835 else "middle" if n["x"] <= 1365 else "right"))

        pairs = []
        if typ != "start":
            if t not in PAIRS:
                errors.append(f"[{i}] {n['en_name']} ({t}) has no audited pairs")
            for trig, eff, cond, val, unit in PAIRS.get(t, []):
                if trig not in KEYWORDS or KEYWORDS[trig][0] not in ("active_trigger", "reactive_trigger"):
                    errors.append(f"[{i}] bad trigger {trig}")
                if eff not in KEYWORDS or KEYWORDS[eff][0] not in ("active_effect", "reactive_effect"):
                    errors.append(f"[{i}] bad effect {eff}")
                pairs.append({
                    "trigger": trig, "effect": eff, "condition": cond,
                    "statDelta": None if val is None else {
                        "value": val, "unit": unit,
                        "kind": "base" if trig == "always_on" else "conditional",
                    },
                })

        excl = n["requirements"].get("exclusive_group")
        if typ == "ability_choice":
            excl = "ability_choice"

        cx = codex.get(norm(n["en_name"]))
        if typ != "start" and not cx:
            errors.append(f"[{i}] {n['en_name']}: no codex entry found")

        # Deduplicated per-node max stat contribution per effect (prevents double-counting
        # when multiple triggers on the same node feed the exact same buff pool, e.g.
        # Beacon Radiance 25% DR from Stagger OR Block, or Punishing Strike +20% max).
        effect_stats: dict[str, dict] = {}
        for p in pairs:
            sd = p["statDelta"]
            if not sd:
                continue
            ef = p["effect"]
            prev = effect_stats.get(ef)
            if prev is None or sd["value"] > prev["value"] or (sd["value"] == prev["value"] and sd["kind"] == "base"):
                effect_stats[ef] = dict(sd)

        icon_path = None
        if n.get("talent_def") and isinstance(n["talent_def"], dict):
            icon_path = n["talent_def"].get("icon")

        nodes_out.append({
            "id": i,
            "talent": t,
            "name": n["en_name"].strip(),
            "type": typ,
            "branch": branch,
            "icon": icon_path,
            "x": round(float(n["x"]), 1),
            "y": round(float(n["y"]), 1),
            "nx": round((n["x"] - minx) / (maxx - minx), 5),
            "ny": round((n["y"] - miny) / (maxy - miny), 5),
            "desc": n["en_desc"].strip(),
            "parents": sorted({w2i[p] for p in n["parents"] if p in w2i}),
            "children": sorted({w2i[c] for c in n["children"] if c in w2i}),
            "exclusiveGroup": excl,
            "requirements": {
                "min_points_spent": n["requirements"].get("min_points_spent", 0),
                "children_unlock_points": n["requirements"].get("children_unlock_points", 0),
                "all_parents_chosen": n["requirements"].get("all_parents_chosen", False),
            },
            "cost": n["cost"],
            "faithCost": FAITH_SPEND.get(t),
            "triggers": sorted({p["trigger"] for p in pairs}),
            "effects": sorted({p["effect"] for p in pairs}),
            "pairs": pairs,
            "effectStats": effect_stats,
            "alerts": ALERTS.get(t, []),
            "codex": cx,
        })

    unknown_talents = set(PAIRS) - set(talent_to_idx)
    if unknown_talents:
        errors.append(f"PAIRS keys not in DB: {sorted(unknown_talents)}")

    # --- adjacency (undirected) for pathing -------------------------------
    adj = defaultdict(set)
    for a, b in edges:
        adj[a].add(b)
        adj[b].add(a)
    for nd in nodes_out:
        nd["neighbors"] = sorted(adj[nd["id"]])

    # --- synergy partners (Trigger <-> Effect feeds) ----------------------
    by_trigger = defaultdict(set)
    for nd in nodes_out:
        for tr in nd["triggers"]:
            by_trigger[tr].add(nd["id"])
    for nd in nodes_out:
        partners = set()
        for ef in nd["effects"]:
            for tr in EFFECT_FEEDS_TRIGGER.get(ef, []):
                partners |= by_trigger[tr]
        fc = nd["faithCost"] or 0
        if nd["type"] == "ability_choice":
            partners |= by_trigger["act_of_faith"]
        if fc >= 10:
            partners |= by_trigger["faith_spent_10"]
        if fc >= 15:
            partners |= by_trigger["faith_spent_15"]
        nd["synergyOut"] = partners - {nd["id"]}
    for nd in nodes_out:
        incoming = {o["id"] for o in nodes_out if nd["id"] in o["synergyOut"]}
        nd["synergy"] = sorted((nd["synergyOut"] | incoming) - {nd["id"]})
    for nd in nodes_out:
        nd["synergyOut"] = sorted(nd["synergyOut"])

    # --- keyword registry (bidirectional) ----------------------------------
    keywords_out = []
    for kid, (quad, label, material, hexv, definition) in KEYWORDS.items():
        side = QUADRANTS[quad]["side"]
        node_ids = sorted({nd["id"] for nd in nodes_out
                           if kid in (nd["triggers"] if side == "trigger" else nd["effects"])})
        linked = defaultdict(set)  # partner keyword -> node ids
        for nd in nodes_out:
            for p in nd["pairs"]:
                if side == "trigger" and p["trigger"] == kid:
                    linked[p["effect"]].add(nd["id"])
                if side == "effect" and p["effect"] == kid:
                    linked[p["trigger"]].add(nd["id"])
        if not node_ids:
            errors.append(f"keyword {kid} has no nodes")
        entry = {
            "id": kid, "label": label, "quadrant": quad, "finish": QUADRANTS[quad]["finish"],
            "side": side, "material": material, "hex": hexv, "definition": definition,
            "caveats": KEYWORD_CAVEATS.get(kid, []),
            "nodes": node_ids,
            ("linkedEffects" if side == "trigger" else "linkedTriggers"):
                {k: sorted(v) for k, v in sorted(linked.items())},
        }
        if side == "effect":
            entry["stackMode"] = "multiplicative" if kid in MULTIPLICATIVE else "additive"
            entry["feeds"] = EFFECT_FEEDS_TRIGGER.get(kid, [])
        else:
            entry["fedBy"] = sorted(e for e, trs in EFFECT_FEEDS_TRIGGER.items() if kid in trs)
        keywords_out.append(entry)

    # --- structural validation --------------------------------------------
    counts = defaultdict(int)
    for nd in nodes_out:
        counts[nd["branch"]] += 1
    upper = counts["upper"]
    lower = counts["left"] + counts["middle"] + counts["right"]
    if (counts["root"], upper, lower) != (1, 25, 76):
        errors.append(f"region counts root/upper/lower = {counts['root']}/{upper}/{lower} (expected 1/25/76)")
    if len(edges) != 188:
        errors.append(f"edge count {len(edges)} (expected 188)")
    # connectivity from root
    seen, stack = {0}, [0]
    while stack:
        for nb in adj[stack.pop()]:
            if nb not in seen:
                seen.add(nb)
                stack.append(nb)
    if len(seen) != 102:
        errors.append(f"only {len(seen)} nodes reachable from root")

    vault = {
        "meta": {
            "archetype": db["tree_meta"]["archetype_name"],
            "patch": PATCH,
            "treeVersion": db["tree_meta"]["version"],
            "pointBudget": db["tree_meta"]["node_points"],
            "maxActsOfFaith": ACT_FAITH_MAX,
            "nodeCount": len(nodes_out),
            "edgeCount": len(edges),
            "bounds": {"minX": minx, "maxX": maxx, "minY": miny, "maxY": maxy},
            "innateAura": {
                "name": "Stirring Rhetoric",
                "desc": "Map-wide +1 Max Wound for human players; allies in Coherency recover 20% of Health damage over 16s.",
            },
            "baseStats": {"health": 200, "toughness": 125, "stamina": 2, "faith": 100, "faithRegen": 1.0, "wounds": 3},
        },
        "quadrants": QUADRANTS,
        "keywords": keywords_out,
        "nodes": nodes_out,
        "edges": sorted([list(e) for e in edges]),
        "exclusiveGroups": {
            "ability_choice": {"max": ACT_FAITH_MAX, "nodes": [nd["id"] for nd in nodes_out if nd["exclusiveGroup"] == "ability_choice"]},
            **{g: {"max": 1, "nodes": [nd["id"] for nd in nodes_out if nd["exclusiveGroup"] == g]}
               for g in sorted({nd["exclusiveGroup"] for nd in nodes_out if nd["exclusiveGroup"] and nd["exclusiveGroup"] != "ability_choice"})},
        },
    }

    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(vault, ensure_ascii=False, indent=1), encoding="utf-8")

    # --- report -------------------------------------------------------------
    sys.stdout.reconfigure(encoding="utf-8")
    print(f"Wrote {OUT} ({OUT.stat().st_size:,} bytes)")
    print(f"nodes={len(nodes_out)} edges={len(edges)} root/upper/lower={counts['root']}/{upper}/{lower}")
    print(f"keywords={len(keywords_out)} pairs={sum(len(n['pairs']) for n in nodes_out)} "
          f"codex-linked={sum(1 for n in nodes_out if n['codex'])}/101")
    print("exclusive groups:", {k: len(v["nodes"]) for k, v in vault["exclusiveGroups"].items()})
    if errors:
        print("\nVALIDATION ERRORS:")
        for e in errors:
            print("  -", e)
        return 1
    print("All validations passed: 102/102 nodes audited.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
