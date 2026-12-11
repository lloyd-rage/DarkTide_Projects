# Phase 1: Sisters Novitiate Talent Tree Topology & 102-Node Code Index

> **Source Ground Truth:** Extracted directly from Patch `1.14.1` decompiled Lua (`dauntless_tree.lua` v9, `dauntless_talents.lua`, `talent_settings_dauntless.lua`) matched 102/102 against official English UI localization.

---

## 1. Structural Overview & Point-Allocation Rules

| Metric / Rule | Code Value (`dauntless_tree.lua`) | Mechanical Meaning |
| :--- | :--- | :--- |
| **Internal Archetype Codename** | `dauntless` | All Novitiate scripts, talents, buffs, and weapon actions use the `dauntless_*` namespace. |
| **Total Nodes in Tree** | **102 nodes** (`cost = 1` each) | 1 Root + 6 Acts of Faith + 19 Act Modifiers + 55 Passives + 3 Keystones + 18 Keystone Modifiers. |
| **Talent Point Budget (Lv. 30)** | `node_points = 30` | The central Root node is pre-allocated; players spend **30 points** freely in any direction from the Root. |
| **Generic Stat-Tax Minor Nodes** | **0** | Unlike older Darktide trees (`+15 Toughness` / `+5% Crit` filler dots), **every single one of the 55 passives** is a bespoke named talent (`dauntless_passive_*`). |
| **Minimum Point Gates** | `min_points_spent = 0` on all nodes | No artificial tier point-gates; reaching any node requires only an unbroken edge path from the Root (`all_parents_chosen = false`, so *any* single connected parent unlocks a child). |
| **Acts of Faith Slot Rule** | Up to **2** `ability_choice` nodes | At the top wheel, you may select **0, 1, or 2** of the 6 Acts of Faith (1 talent point each). Selecting 0 or 1 saves points for passives (and interacts directly with *Auto-Chastise* modifiers). |
| **Fixed Class Aura** | *Stirring Rhetoric* (Innate) | Not a talent tree choice—built directly into the base archetype (`dauntless_archetype.lua`), freeing all lower-tree points for passives and Keystones. |

### Complete Mutual-Exclusion (`exclusive_group`) Locks in the Tree

Across all 102 nodes, the Lua layout enforces **5 `exclusive_group` locks** (plus the global max-2 cap on `ability_choice` Acts of Faith):

1. **`ability_choice` (Max 2 of 6):** *Sanctification Grenade*, *Neural Whip*, *Icon of Purity*, *Auto-Broadcaster*, *Shield of Aversion*, *Chirurgeon's Tools*
2. **`keystones` (Max 1 of 3):** *Sainted Reliquae* vs. *God Emperor's Beacon* vs. *Auto-Chastise*
3. **`keystone_1_1` (Max 1 of 2, under *Sainted Reliquae*):** *Empowerment Through Repetition* vs. *Battlefield Meditation*
4. **`buff_drone_1` (Max 1 of 2, under *Auto-Broadcaster*):** *Admonishing Sermon* vs. *Enfeebling Sermon*
5. **`keystone_2` (Max 1 of 2, under *God Emperor's Beacon*):** *Pious Scorn* vs. *Burning Light*
6. **`whip_1` (Max 1 of 2, under *Neural Whip*):** *Pin-Point Lash* vs. *Chastising Neural Whip*

*(Note: Under **Auto-Chastise**, none of the 6 Keystone Modifiers have a hard Lua `exclusive_group` lock, though **Pious Mantra** rewards equipping Acts of Faith while **Catechism of Austerity** scales when equipping fewer/zero Acts of Faith.)*

---

## 2. High-Level Topology Diagram

The Sisters Novitiate tree uses a **radial spoke-wheel above the Root** (`y ≤ 1059`) for the 6 Acts of Faith and a **3-column braided lattice below the Root** (`y = 1445 → 2945`) connected by **10 cross-branch bridge edges**. Notably, the 3 Keystones sit **mid-column** (`y = 2090`) with deep passive clusters continuing beneath them (`y = 2465 → 2945`), and each column features **outer flanking rails** that allow bypassing a Keystone to reach deep bottom-tier passives in a secondary branch!

```mermaid
flowchart TD
    subgraph Upper["Upper Wheel: 6 Acts of Faith + 19 Modifiers (Phase 2)"]
        A1["Sanctification Grenade<br/>(3 Modifiers)"]
        A2["Neural Whip<br/>(4 Modifiers, 1 Lock Pair)"]
        A3["Icon of Purity<br/>(3 Modifiers)"]
        A4["Auto-Broadcaster<br/>(3 Modifiers, 1 Lock Pair)"]
        A5["Shield of Aversion<br/>(3 Modifiers)"]
        A6["Chirurgeon's Tools<br/>(3 Modifiers)"]
    end

    ROOT(("Sisters Novitiate<br/>Central Root (1095, 1065)"))
    ROOT --> A1 & A2 & A3 & A4 & A5 & A6

    subgraph Left["Left Branch: Ranged & Support — 25 Nodes (Phase 3)"]
        L_ENTRY["Entry: Strength in Congregation (755, 1445)"]
        L_UPPER["Upper Left Passives (y = 1625–1985)"]
        L_KEY["Keystone: Sainted Reliquae (560, 2090)<br/>+ 6 Modifiers (1 Lock Pair)"]
        L_LOWER["Deep Left Passives (y = 2465–2945)"]
        L_ENTRY --> L_UPPER --> L_KEY --> L_LOWER
        L_UPPER -. "Outer Bypass Rails" .-> L_LOWER
    end

    subgraph Mid["Middle Branch: Tank, Block & Sanctification — 25 Nodes (Phase 4)"]
        M_ENTRY["Entries via Bridges: Inspiring Aura & Effort Brings Reward (y = 1625)"]
        M_UPPER["Upper Mid Passives (y = 1805–1985)"]
        M_KEY["Keystone: God Emperor's Beacon (1100, 2090)<br/>+ 6 Modifiers (1 Lock Pair)"]
        M_LOWER["Deep Mid Passives (y = 2465–2945)"]
        M_ENTRY --> M_UPPER --> M_KEY --> M_LOWER
        M_UPPER -. "Outer Bypass Rails" .-> M_LOWER
    end

    subgraph Right["Right Branch: Melee Aggression & Sustain — 26 Nodes (Phase 5)"]
        R_ENTRY["Entry: Restored by Violence (1475, 1445)"]
        R_UPPER["Upper Right Passives (y = 1625–1985)"]
        R_KEY["Keystone: Auto-Chastise (1640, 2090)<br/>+ 6 Modifiers (0 Hard Locks)"]
        R_LOWER["Deep Right Passives (y = 2465–2945)"]
        R_ENTRY --> R_UPPER --> R_KEY --> R_LOWER
        R_UPPER -. "Outer Bypass Rails" .-> R_LOWER
    end

    ROOT --> L_ENTRY
    ROOT --> R_ENTRY
    L_ENTRY <--> M_ENTRY
    R_ENTRY <--> M_ENTRY
    L_UPPER <--> M_UPPER
    M_UPPER <--> R_UPPER
```

### Cross-Branch Horizontal Bridges (Lower Tree)

Notice that the Root node connects downward **only** to the Left entry node and Right entry node—entering the Middle column requires crossing one of the upper diagonal/horizontal bridges! Here are all cross-branch connections between Left (`x < 835`), Middle (`835 ≤ x ≤ 1365`), and Right (`x > 1365`):

| Vertical Tier (`y`) | From Branch & Node | ↔ | To Branch & Node |
| :---: | :--- | :---: | :--- |
| `1445` | **Left:** Strength in Congregation `(755, 1445)` | ↔ | **Middle:** Inspiring Aura `(935, 1625)` |
| `1445` | **Middle:** Effort Brings Reward `(1295, 1625)` | ↔ | **Right:** Restored by Violence `(1475, 1445)` |
| `1625` | **Left:** Emboldened by Persecution `(755, 1625)` | ↔ | **Middle:** Shared Boon `(855, 1805)` |
| `1625` | **Middle:** Effort Brings Reward `(1295, 1625)` | ↔ | **Right:** Righteous Fury `(1375, 1805)` |
| `1805` | **Left:** Sanctioned Slaughter `(655, 1805)` | ↔ | **Middle:** Shared Boon `(855, 1805)` |
| `1805` | **Left:** Sanctified Restoration `(755, 1985)` | ↔ | **Middle:** Shared Boon `(855, 1805)` |
| `1805` | **Middle:** Inviolable Onslaught `(1175, 1805)` | ↔ | **Right:** Righteous Fury `(1375, 1805)` |
| `1805` | **Middle:** Sanctified Punishment `(1295, 1985)` | ↔ | **Right:** Righteous Fury `(1375, 1805)` |
| `1985` | **Left:** Sanctified Restoration `(755, 1985)` | ↔ | **Middle:** Lethal Proximity `(935, 1985)` |
| `1985` | **Middle:** Sanctified Punishment `(1295, 1985)` | ↔ | **Right:** Might of the Ecclesiarchy `(1475, 1985)` |

---

## 3. Zone 1 (Phase 2 Scope): Root & Upper Wheel — Acts of Faith (26 Nodes)

Grouped by each of the 6 **Acts of Faith** spoke clusters radiating from the Central Root:

| # | In-Game Name | Type & Locks | Coords `(x, y)` | Connected Nodes | Lua Talent & Buff/Ability IDs |
| :---: | :--- | :--- | :---: | :--- | :--- |
| 1 | **Sisters Novitiate (Root)** | Root | `(1095, 1065)` | **Out:** Strength in Congregation, Restored by Violence, Icon of Purity, Chirurgeon's Tools, Sanctification Grenade, Auto-Broadcaster, Neural Whip, Shield of Aversion | *(Root Start Anchor)* |
| 2 | **Sanctification Grenade** | **Act of Faith** | `(609, 1059)` | **In:** Root<br>**Mods:** Purifying Fumes, Obscuring Incense, Sanctification Blast | `dauntless_ability_holy_grenade`<br>ability: `dauntless_holy_grenade` |
| 3 | Purifying Fumes | Act Modifier | `(410, 935)` | **In:** Sanctification Grenade<br>**Out:** — | `dauntless_ability_holy_grenade_cleanse`<br>rule: `dauntless_holy_grenade_cleanse` |
| 4 | Obscuring Incense | Act Modifier | `(395, 1085)` | **In:** Sanctification Grenade<br>**Out:** — | `dauntless_ability_holy_grenade_smoke`<br>rule: `dauntless_holy_grenade_smoke` |
| 5 | Sanctification Blast | Act Modifier | `(395, 1234)` | **In:** Sanctification Grenade<br>**Out:** — | `dauntless_ability_holy_grenade_condemning` |
| 6 | **Neural Whip** | **Act of Faith** | `(700, 776)` | **In:** Root<br>**Mods:** Whip Into Frenzy, Invigorating Lashes, Pin-Point Lash, Chastising Neural Whip | `dauntless_ability_whip`<br>ability: `dauntless_whip` |
| 7 | Whip Into Frenzy | Act Modifier | `(647, 537)` | **In:** Neural Whip<br>**Out:** — | `dauntless_ability_whip_allies`<br>rule: `dauntless_ally_hit_by_whip` |
| 8 | Pin-Point Lash | Act Modifier<br>*(Locks: Chastising Neural Whip)* | `(567, 617)` | **In:** Neural Whip<br>**Out:** — | `dauntless_ability_whip_focused_attacks`<br>rule: `dauntless_ability_whip_focused_attacks` |
| 9 | Invigorating Lashes | Act Modifier | `(501, 708)` | **In:** Neural Whip<br>**Out:** — | `dauntless_ability_whip_replenish_toughness`<br>rule: `dauntless_ability_whip_replenish_toughness` |
| 10 | Chastising Neural Whip | Act Modifier<br>*(Locks: Pin-Point Lash)* | `(449, 809)` | **In:** Neural Whip<br>**Out:** — | `dauntless_ability_whip_holy_debuff`<br>rule: `dauntless_ability_whip_holy_debuff` |
| 11 | **Icon of Purity** | **Act of Faith** | `(940, 602)` | **In:** Root<br>**Mods:** Fear The God-Emperor, Pious Rebuke, Inspiring Sacrifice. | `dauntless_ability_banner`<br>ability: `dauntless_banner` |
| 12 | Fear The God-Emperor | Act Modifier | `(1039, 368)` | **In:** Icon of Purity<br>**Out:** — | `dauntless_ability_banner_vs_monsters` |
| 13 | Pious Rebuke | Act Modifier | `(892, 400)` | **In:** Icon of Purity<br>**Out:** — | `dauntless_ability_banner_shout`<br>rule: `dauntless_banner_shout` |
| 14 | Inspiring Sacrifice. | Act Modifier | `(755, 461)` | **In:** Icon of Purity<br>**Out:** — | `dauntless_ability_banner_faith_return`<br>rule: `dauntless_banner_returns_faith_on_damage_taken` |
| 15 | **Auto-Broadcaster** | **Act of Faith** | `(1237, 602)` | **In:** Root<br>**Mods:** Admonishing Sermon, Enfeebling Sermon, Pious Sermon | `dauntless_ability_buff_drone`<br>ability: `dauntless_buff_drone` |
| 16 | Admonishing Sermon | Act Modifier<br>*(Locks: Enfeebling Sermon)* | `(1190, 368)` | **In:** Auto-Broadcaster<br>**Out:** — | `dauntless_ability_buff_drone_suppression`<br>rule: `dauntless_buff_drone_suppression` |
| 17 | Pious Sermon | Act Modifier | `(1337, 400)` | **In:** Auto-Broadcaster<br>**Out:** — | `dauntless_ability_buff_drone_holy`<br>rule: `dauntless_buff_drone_holy` |
| 18 | Enfeebling Sermon | Act Modifier<br>*(Locks: Admonishing Sermon)* | `(1475, 461)` | **In:** Auto-Broadcaster<br>**Out:** — | `dauntless_ability_buff_drone_brittleness`<br>rule: `dauntless_buff_drone_brittleness` |
| 19 | **Shield of Aversion** | **Act of Faith** | `(1477, 776)` | **In:** Root<br>**Mods:** Shield of Resolve, Unshakeable Faith, Shield of Sanctification | `dauntless_ability_prayer`<br>ability: `dauntless_prayer` |
| 20 | Shield of Sanctification | Act Modifier | `(1596, 549)` | **In:** Shield of Aversion<br>**Out:** — | `dauntless_ability_prayer_holy`<br>rule: `dauntless_prayer_holy` |
| 21 | Unshakeable Faith | Act Modifier | `(1697, 661)` | **In:** Shield of Aversion<br>**Out:** — | `dauntless_ability_prayer_bubble` |
| 22 | Shield of Resolve | Act Modifier | `(1772, 792)` | **In:** Shield of Aversion<br>**Out:** — | `dauntless_ability_empowering_prayer`<br>rule: `dauntless_empowering_prayer` |
| 23 | **Chirurgeon's Tools** | **Act of Faith** | `(1569, 1059)` | **In:** Root<br>**Mods:** Swift Response, Blessed Salve, Miraculous Recovery | `dauntless_ability_syringe`<br>ability: `dauntless_syringe` |
| 24 | Swift Response | Act Modifier | `(1819, 935)` | **In:** Chirurgeon's Tools<br>**Out:** — | `dauntless_ability_syringe_dash`<br>rule: `allow_dash` |
| 25 | Blessed Salve | Act Modifier | `(1835, 1085)` | **In:** Chirurgeon's Tools<br>**Out:** — | `dauntless_ability_syringe_cleanse`<br>rule: `dauntless_syringe_cleanse` |
| 26 | Miraculous Recovery | Act Modifier | `(1835, 1234)` | **In:** Chirurgeon's Tools<br>**Out:** — | `dauntless_ability_syringe_group_heal`<br>rule: `dauntless_syringe_group_heal` |

---

## 4. Zone 2 (Phase 3 Scope): Left Branch — Ranged, Faith & *Sainted Reliquae* (25 Nodes)

Covers all Left-column nodes (`x < 835`, `y = 1350 → 2690`), culminating in the **Sainted Reliquae** (`dauntless_keystone_spell_slinger`) Keystone and its 6 modifiers.

| # | In-Game Name | Type & Locks | Coords `(x, y)` | Parents → Children | Lua Talent & Buff/Rule IDs |
| :---: | :--- | :--- | :---: | :--- | :--- |
| 27 | Strength in Congregation | Passive | `(755, 1445)` | **In:** Sisters Novitiate (Root)<br>**Out:** Inspiring Aura, Emboldened by Persecution, Punishing Shot | `dauntless_passive_toughness_share` |
| 28 | Punishing Shot | Passive | `(575, 1625)` | **In:** Strength in Congregation<br>**Out:** Sanctioned Slaughter, Zealous Focus | `dauntless_passive_weakspot_toughness` |
| 29 | Emboldened by Persecution | Passive | `(755, 1625)` | **In:** Strength in Congregation<br>**Out:** Sanctioned Slaughter, Shared Boon | `dauntless_passive_ranged_kills_restore_toughness_over_time` |
| 30 | Zealous Focus | Passive | `(455, 1805)` | **In:** Punishing Shot, Sanctioned Slaughter<br>**Out:** Apostate Execution, Empowered by the Divine, Sanctioned Slaughter | `dauntless_passive_increased_weakspot_damage` |
| 31 | Sanctioned Slaughter | Passive | `(655, 1805)` | **In:** Punishing Shot, Emboldened by Persecution, Zealous Focus, Shared Boon<br>**Out:** Zealous Focus, Sanctified Restoration, Shared Boon, Empowered by the Divine | `dauntless_passive_ranged_dmg_on_elite_kill` |
| 32 | Apostate Execution | Passive | `(395, 1985)` | **In:** Empowered by the Divine, Zealous Focus<br>**Out:** Sainted Reliquae, Empowered by the Divine, Sanctified Ammunition | `dauntless_passive_elite_and_special_ranged_kills_increase_ability_resource_restored` |
| 33 | Empowered by the Divine | Passive | `(575, 1985)` | **In:** Apostate Execution, Sanctified Restoration, Zealous Focus, Sanctioned Slaughter<br>**Out:** Sainted Reliquae, Apostate Execution, Sanctified Restoration | `dauntless_passive_strength_on_ability_used` |
| 34 | Sanctified Restoration | Passive | `(755, 1985)` | **In:** Empowered by the Divine, Lethal Proximity, Sanctioned Slaughter, Shared Boon<br>**Out:** Sainted Reliquae, Empowered by the Divine, Relentless Barrage, Lethal Proximity | `dauntless_passive_sanctification_toughness` |
| 35 | **Sainted Reliquae** | **Keystone**<br>*(Locks: God Emperor's Beacon, Auto-Chastise)* | `(560, 2090)` | **In:** Empowered by the Divine, Apostate Execution, Sanctified Restoration<br>**Out:** Sainted Fury, Echoes of Faith | `dauntless_keystone_spell_slinger` |
| 36 | Sainted Fury | Keystone Mod | `(485, 2225)` | **In:** Sainted Reliquae, Revered Reliquae<br>**Out:** Revered Reliquae, Empowerment Through Repetition | `dauntless_keystone_spell_slinger_improved_attack_mode`<br>rule: `dauntless_keystone_spell_slinger_improved_attack_mode` |
| 37 | Revered Reliquae | Keystone Mod | `(575, 2225)` | **In:** Sainted Fury, Echoes of Faith<br>**Out:** Empowerment Through Repetition, Battlefield Meditation, Deafening Oratory, Echoes of Faith, Sainted Fury | `dauntless_keystone_spell_slinger_extra_ability_resource` |
| 38 | Echoes of Faith | Keystone Mod | `(665, 2225)` | **In:** Sainted Reliquae, Revered Reliquae<br>**Out:** Battlefield Meditation, Revered Reliquae | `dauntless_keystone_spell_slinger_lingering_modes`<br>rule: `dauntless_keystone_spell_slinger_modes_lingering_on_exit` |
| 39 | Empowerment Through Repetition | Keystone Mod<br>*(Locks: Battlefield Meditation)* | `(485, 2345)` | **In:** Sainted Fury, Revered Reliquae, Deafening Oratory<br>**Out:** Deafening Oratory, Inspiring Piety | `dauntless_keystone_spell_slinger_empowered_modes`<br>rule: `dauntless_keystone_spell_slinger_empowered_modes_on_consecutive_use` |
| 40 | Deafening Oratory | Keystone Mod | `(575, 2345)` | **In:** Revered Reliquae, Battlefield Meditation, Empowerment Through Repetition<br>**Out:** Empowerment Through Repetition, Battlefield Meditation, Inspiring Piety | `dauntless_keystone_spell_slinger_shout_on_trigger`<br>rule: `dauntless_keystone_spell_slinger_shout_on_trigger` |
| 41 | Battlefield Meditation | Keystone Mod<br>*(Locks: Empowerment Through Repetition)* | `(665, 2345)` | **In:** Echoes of Faith, Revered Reliquae, Deafening Oratory<br>**Out:** Deafening Oratory, Inspiring Piety | `dauntless_keystone_spell_slinger_tranquility_mode`<br>rule: `dauntless_keystone_spell_slinger_can_enter_tranquility_mode` |
| 42 | Sanctified Ammunition | Passive | `(395, 2465)` | **In:** Inspiring Piety, Apostate Execution<br>**Out:** Inspiring Piety, Protection Through Persecution, Purge the Unclean | `dauntless_passive_increased_ammo_reserve` |
| 43 | Inspiring Piety | Passive | `(575, 2465)` | **In:** Deafening Oratory, Battlefield Meditation, Empowerment Through Repetition, Sanctified Ammunition, Relentless Barrage<br>**Out:** Protection Through Persecution, Sanctified Ammunition, Relentless Barrage, Beatific Ballistics | `dauntless_passive_ally_ranged_on_ability` |
| 44 | Relentless Barrage | Passive | `(755, 2465)` | **In:** Inspiring Piety, Sanctified Restoration<br>**Out:** Inspiring Piety, Vital Ruin, Beatific Ballistics | `dauntless_passive_cleave_ranged_reload` |
| 45 | Protection Through Persecution | Passive | `(485, 2585)` | **In:** Inspiring Piety, Sanctified Ammunition, Beatific Ballistics<br>**Out:** Path of the Reliquarius, Blessed are His Warriors, Beatific Ballistics | `dauntless_passive_ranged_specials_and_elite_kills_give_tdr` |
| 46 | Beatific Ballistics | Passive | `(665, 2585)` | **In:** Inspiring Piety, Relentless Barrage, Protection Through Persecution<br>**Out:** Path of the Reliquarius, Unstoppable Crusader, Protection Through Persecution | `dauntless_passive_ranged_holy_debuff` |
| 47 | Path of the Reliquarius | Passive | `(575, 2705)` | **In:** Protection Through Persecution, Beatific Ballistics<br>**Out:** Blessed are His Warriors, Unstoppable Crusader | `dauntless_keystone_increased_ability_resource` |
| 48 | Blessed are His Warriors | Passive | `(485, 2825)` | **In:** Path of the Reliquarius, Protection Through Persecution, Unstoppable Crusader<br>**Out:** Purge the Unclean, Unstoppable Crusader | `dauntless_passive_monster_faith` |
| 49 | Unstoppable Crusader | Passive | `(665, 2825)` | **In:** Beatific Ballistics, Blessed are His Warriors, Path of the Reliquarius<br>**Out:** Vital Ruin, Blessed are His Warriors | `dauntless_passive_suppression_immune` |
| 50 | Purge the Unclean | Passive | `(395, 2945)` | **In:** Vital Ruin, Sanctified Ammunition, Blessed are His Warriors<br>**Out:** Vital Ruin | `dauntless_passive_ranged_damage_on_elites_monsters_captains` |
| 51 | Vital Ruin | Passive | `(755, 2945)` | **In:** Purge the Unclean, Relentless Barrage, Unstoppable Crusader<br>**Out:** Purge the Unclean | `dauntless_passive_ranged_damage_for_current_health` |

---

## 5. Zone 3 (Phase 4 Scope): Middle Branch — Defense, Block, Sanctification & *God Emperor's Beacon* (25 Nodes)

Covers all Center-column nodes (`835 ≤ x ≤ 1365`, `y = 1530 → 2690`), culminating in the **God Emperor's Beacon** (`dauntless_keystone_radiance`) Keystone and its 6 modifiers.

| # | In-Game Name | Type & Locks | Coords `(x, y)` | Parents → Children | Lua Talent & Buff/Rule IDs |
| :---: | :--- | :--- | :---: | :--- | :--- |
| 52 | Inspiring Aura | Passive | `(935, 1625)` | **In:** Strength in Congregation<br>**Out:** Beacon of Virtue, Shared Boon | `dauntless_passive_allies_get_toughness_replenishment_and_corruption_resistance` |
| 53 | Effort Brings Reward | Passive | `(1295, 1625)` | **In:** Restored by Violence<br>**Out:** Righteous Fury, Inviolable Onslaught | `dauntless_passive_spent_stamina_replenish_toughness` |
| 54 | Shared Boon | Passive | `(855, 1805)` | **In:** Emboldened by Persecution, Inspiring Aura, Beacon of Virtue, Sanctioned Slaughter<br>**Out:** Sanctioned Slaughter, Beacon of Virtue, Sanctified Restoration, Lethal Proximity | `dauntless_passive_toughness_sharing` |
| 55 | Beacon of Virtue | Passive | `(1055, 1805)` | **In:** Inspiring Aura, Shared Boon<br>**Out:** Hardened Warrior, Lethal Proximity, Shared Boon | `dauntless_passive_coherency_radius_increase` |
| 56 | Inviolable Onslaught | Passive | `(1175, 1805)` | **In:** Effort Brings Reward, Righteous Fury<br>**Out:** Hardened Warrior, Righteous Fury, Sanctified Punishment | `dauntless_passive_windup_is_uninterruptible` |
| 57 | Lethal Proximity | Passive | `(935, 1985)` | **In:** Beacon of Virtue, Hardened Warrior, Sanctified Restoration, Shared Boon<br>**Out:** God Emperor's Beacon, Hardened Warrior, Expert Duellist, Sanctified Restoration | `dauntless_passive_damage_vs_close_targets` |
| 58 | Hardened Warrior | Passive | `(1115, 1985)` | **In:** Beacon of Virtue, Lethal Proximity, Inviolable Onslaught, Sanctified Punishment<br>**Out:** God Emperor's Beacon, Lethal Proximity, Sanctified Punishment | `dauntless_passive_toughness_boost`<br>buff: `dauntless_passive_toughness_and_tdr` |
| 59 | Sanctified Punishment | Passive | `(1295, 1985)` | **In:** Righteous Fury, Inviolable Onslaught, Hardened Warrior, Might of the Ecclesiarchy<br>**Out:** Hardened Warrior, God Emperor's Beacon, Might of the Ecclesiarchy, Sanctified Retribution | `dauntless_passive_sanctification_melee_hits` |
| 60 | **God Emperor's Beacon** | **Keystone**<br>*(Locks: Sainted Reliquae, Auto-Chastise)* | `(1100, 2090)` | **In:** Hardened Warrior, Lethal Proximity, Sanctified Punishment<br>**Out:** Burning Light, Pious Scorn | `dauntless_keystone_radiance` |
| 61 | Pious Scorn | Keystone Mod<br>*(Locks: Burning Light)* | `(1025, 2225)` | **In:** God Emperor's Beacon, Divine Weapon<br>**Out:** Revitalising Aura, Divine Weapon, Reverberations of Faith | `dauntless_keystone_radiance_holy`<br>rule: `dauntless_keystone_radiance_triggers_aoe_holy` |
| 62 | Divine Weapon | Keystone Mod | `(1115, 2225)` | **In:** Pious Scorn, Burning Light<br>**Out:** Reverberations of Faith, Pious Scorn, Burning Light | `dauntless_keystone_radiance_damage_vs_burn_holy`<br>rule: `dauntless_keystone_radiance_gives_damage_vs_burning` |
| 63 | Burning Light | Keystone Mod<br>*(Locks: Pious Scorn)* | `(1205, 2225)` | **In:** God Emperor's Beacon, Divine Weapon<br>**Out:** God Emperor Guide Me, Divine Weapon, Reverberations of Faith | `dauntless_keystone_radiance_burn`<br>rule: `dauntless_keystone_radiance_triggers_aoe_burn` |
| 64 | Revitalising Aura | Keystone Mod | `(1025, 2345)` | **In:** Pious Scorn, Reverberations of Faith<br>**Out:** Reverberations of Faith, Blessed Constitution | `dauntless_keystone_radiance_stamina_toughness_on_kill` |
| 65 | Reverberations of Faith | Keystone Mod | `(1115, 2345)` | **In:** Divine Weapon, Revitalising Aura, God Emperor Guide Me, Burning Light, Pious Scorn<br>**Out:** Revitalising Aura, God Emperor Guide Me, Blessed Constitution | `dauntless_keystone_radiance_linger`<br>rule: `dauntless_keystone_radiance_bonuses_linger_on_activation` |
| 66 | God Emperor Guide Me | Keystone Mod | `(1205, 2345)` | **In:** Burning Light, Reverberations of Faith<br>**Out:** Reverberations of Faith, Blessed Constitution | `dauntless_keystone_radiance_attack_speed`<br>rule: `dauntless_keystone_radiance_gives_attack_speed_on_proc` |
| 67 | Expert Duellist | Passive | `(935, 2465)` | **In:** Lethal Proximity, Blessed Constitution<br>**Out:** Unkillable, Blessed Constitution, My Faith is Unbreakable | `dauntless_passive_stacking_block_cost_reduction` |
| 68 | Blessed Constitution | Passive | `(1115, 2465)` | **In:** Revitalising Aura, Reverberations of Faith, God Emperor Guide Me, Expert Duellist, Sanctified Retribution<br>**Out:** Expert Duellist, My Faith is Unbreakable, Sanctified Protection, Sanctified Retribution | `dauntless_passive_wound_bonus` |
| 69 | Sanctified Retribution | Passive | `(1295, 2465)` | **In:** Blessed Constitution, Sanctified Punishment<br>**Out:** Shield of Faith, Blessed Constitution, Sanctified Protection | `dauntless_passive_sanctification_toughness_damage_taken` |
| 70 | My Faith is Unbreakable | Passive | `(1025, 2585)` | **In:** Blessed Constitution, Sanctified Protection, Expert Duellist<br>**Out:** Protective Mantra, Accusing Oratory, Sanctified Protection | `dauntless_passive_block_unblockables_with_ability_resource` |
| 71 | Sanctified Protection | Passive | `(1205, 2585)` | **In:** Blessed Constitution, My Faith is Unbreakable, Sanctified Retribution<br>**Out:** Uncorruptable, My Faith is Unbreakable, Accusing Oratory | `dauntless_passive_sanctification_defense` |
| 72 | Accusing Oratory | Passive | `(1115, 2705)` | **In:** My Faith is Unbreakable, Sanctified Protection<br>**Out:** Protective Mantra, Uncorruptable | `dauntless_passive_double_tag_taunt`<br>rule: `dauntless_passive_double_tag_taunt` |
| 73 | Protective Mantra | Passive | `(1025, 2825)` | **In:** Accusing Oratory, Uncorruptable, My Faith is Unbreakable<br>**Out:** Unkillable, Uncorruptable | `dauntless_passive_power_level_and_damage_reduction_on_corruption_heal` |
| 74 | Uncorruptable | Passive | `(1205, 2825)` | **In:** Protective Mantra, Accusing Oratory, Sanctified Protection<br>**Out:** Shield of Faith, Protective Mantra | `dauntless_passive_corruption_heal_on_interval` |
| 75 | Unkillable | Passive | `(935, 2945)` | **In:** Shield of Faith, Protective Mantra, Expert Duellist<br>**Out:** Shield of Faith | `dauntless_passive_unkillable_revive` |
| 76 | Shield of Faith | Passive | `(1295, 2945)` | **In:** Unkillable, Uncorruptable, Sanctified Retribution<br>**Out:** Unkillable | `dauntless_passive_reduced_damage_taken_based_on_current_ability_resource` |

---

## 6. Zone 4 (Phase 5 Scope): Right Branch — Melee Aggression, Sustain & *Auto-Chastise* (26 Nodes)

Covers all Right-column nodes (`x > 1365`, `y = 1350 → 2690`), culminating in the **Auto-Chastise** (`dauntless_keystone_auto_chastise`) Keystone and its 6 modifiers.

| # | In-Game Name | Type & Locks | Coords `(x, y)` | Parents → Children | Lua Talent & Buff/Rule IDs |
| :---: | :--- | :--- | :---: | :--- | :--- |
| 77 | Restored by Violence | Passive | `(1475, 1445)` | **In:** Sisters Novitiate (Root)<br>**Out:** Effort Brings Reward, Driven by Faith, Hammer Blows | `dauntless_passive_toughness_on_hit` |
| 78 | Driven by Faith | Passive | `(1475, 1625)` | **In:** Restored by Violence<br>**Out:** Blessed Swiftness, Righteous Fury | `dauntless_passive_melee_hits_dmg` |
| 79 | Hammer Blows | Passive | `(1655, 1625)` | **In:** Restored by Violence<br>**Out:** Fleet of Foot, Blessed Swiftness | `dauntless_passive_heavy_attacks_increases_heavy_attacks_damage` |
| 80 | Righteous Fury | Passive | `(1375, 1805)` | **In:** Driven by Faith, Effort Brings Reward, Blessed Swiftness, Inviolable Onslaught<br>**Out:** Blessed Swiftness, Inviolable Onslaught, Sanctified Punishment, Might of the Ecclesiarchy | `dauntless_passive_damage_on_melee_multi_hit` |
| 81 | Blessed Swiftness | Passive | `(1575, 1805)` | **In:** Driven by Faith, Righteous Fury, Fleet of Foot, Hammer Blows<br>**Out:** Resolute, Righteous Fury, Fleet of Foot, Might of the Ecclesiarchy | `dauntless_passive_attack_speed_based_on_faith` |
| 82 | Fleet of Foot | Passive | `(1775, 1805)` | **In:** Blessed Swiftness, Hammer Blows<br>**Out:** Resolute, Ardent Vengeance, Blessed Swiftness | `dauntless_passive_ranged_defense_while_sprinting` |
| 83 | Might of the Ecclesiarchy | Passive | `(1475, 1985)` | **In:** Righteous Fury, Blessed Swiftness, Resolute, Sanctified Punishment<br>**Out:** Resolute, Auto-Chastise, Miraculous Replenishment, Sanctified Punishment | `dauntless_passive_melee_hits_give_impact` |
| 84 | Resolute | Passive | `(1655, 1985)` | **In:** Blessed Swiftness, Ardent Vengeance, Fleet of Foot, Might of the Ecclesiarchy<br>**Out:** Auto-Chastise, Ardent Vengeance, Might of the Ecclesiarchy | `dauntless_passive_melee_faith_scaling` |
| 85 | Ardent Vengeance | Passive | `(1835, 1985)` | **In:** Resolute, Fleet of Foot<br>**Out:** Resolute, Auto-Chastise, Conduit of His Will | `dauntless_passive_melee_kills_increase_ability_resource_restored` |
| 86 | **Auto-Chastise** | **Keystone**<br>*(Locks: Sainted Reliquae, God Emperor's Beacon)* | `(1640, 2090)` | **In:** Resolute, Ardent Vengeance, Might of the Ecclesiarchy<br>**Out:** Catechism of Rivening, Pious Mantra, Catechism of Aversion | `dauntless_keystone_auto_chastise` |
| 87 | Pious Mantra | Keystone Mod | `(1565, 2225)` | **In:** Auto-Chastise<br>**Out:** Catechism of Devotion | `dauntless_keystone_auto_chastise_abilities`<br>rule: `dauntless_keystone_auto_chastise_reduces_resource_cost` |
| 88 | Catechism of Rivening | Keystone Mod | `(1655, 2225)` | **In:** Auto-Chastise<br>**Out:** Catechism of Devotion, Catechism of Austerity, Catechism of Repulsion | `dauntless_keystone_auto_chastise_rending`<br>rule: `dauntless_keystone_auto_chastise_gives_rending_at_stacks` |
| 89 | Catechism of Aversion | Keystone Mod | `(1745, 2225)` | **In:** Auto-Chastise<br>**Out:** Catechism of Austerity | `dauntless_keystone_auto_chastise_damage_taken_faith`<br>rule: `dauntless_keystone_auto_chastise_increase_damage_absorbtion` |
| 90 | Catechism of Devotion | Keystone Mod | `(1565, 2345)` | **In:** Pious Mantra, Catechism of Rivening, Catechism of Repulsion<br>**Out:** Catechism of Repulsion, Unshakeable Belief | `dauntless_keystone_auto_chastise_faith_gen`<br>rule: `dauntless_keystone_auto_chastise_gives_resource_regen` |
| 91 | Catechism of Repulsion | Keystone Mod | `(1655, 2345)` | **In:** Catechism of Rivening, Catechism of Austerity, Catechism of Devotion<br>**Out:** Catechism of Devotion, Catechism of Austerity, Unshakeable Belief | `dauntless_keystone_auto_chastise_toughness`<br>rule: `dauntless_keystone_auto_chastise_restores_toughness_on_kill` |
| 92 | Catechism of Austerity | Keystone Mod | `(1745, 2345)` | **In:** Catechism of Aversion, Catechism of Rivening, Catechism of Repulsion<br>**Out:** Catechism of Repulsion, Unshakeable Belief | `dauntless_keystone_auto_chastise_no_abilities`<br>rule: `dauntless_keystone_auto_chastise_increased_max_stacks_with_no_abilities` |
| 93 | Miraculous Replenishment | Passive | `(1475, 2465)` | **In:** Unshakeable Belief, Might of the Ecclesiarchy<br>**Out:** Unshakeable Belief, Bloodlust, Miraculous Resilience | `dauntless_passive_melee_kills_reload_ammo` |
| 94 | Unshakeable Belief | Passive | `(1655, 2465)` | **In:** Catechism of Devotion, Catechism of Repulsion, Catechism of Austerity, Bloodlust, Conduit of His Will, Miraculous Replenishment<br>**Out:** Conduit of His Will, Miraculous Replenishment, Bloodlust, Unburdened | `dauntless_passive_stun_immunity` |
| 95 | Conduit of His Will | Passive | `(1835, 2465)` | **In:** Unshakeable Belief, Ardent Vengeance<br>**Out:** Unshakeable Belief, Press the Advantage, Unburdened | `dauntless_passive_aoe_push_and_attack_speed_on_resource_consumption` |
| 96 | Bloodlust | Passive | `(1565, 2585)` | **In:** Unshakeable Belief, Miraculous Replenishment, Unburdened<br>**Out:** Unshakeable Belief, Path of the Penitent, Punishing Strike, Unburdened | `dauntless_passive_stamina_on_melee_kill` |
| 97 | Unburdened | Passive | `(1745, 2585)` | **In:** Unshakeable Belief, Conduit of His Will, Bloodlust<br>**Out:** Path of the Penitent, Purifying Flame, Bloodlust | `dauntless_passive_dodge_toughness` |
| 98 | Path of the Penitent | Passive | `(1655, 2705)` | **In:** Bloodlust, Unburdened<br>**Out:** Punishing Strike, Purifying Flame | `dauntless_keystone_increased_ability_resource_regen_health_scaling` |
| 99 | Punishing Strike | Passive | `(1565, 2825)` | **In:** Bloodlust, Path of the Penitent, Purifying Flame<br>**Out:** Miraculous Resilience, Purifying Flame | `dauntless_passive_increased_melee_damage_on_first_target` |
| 100 | Purifying Flame | Passive | `(1745, 2825)` | **In:** Path of the Penitent, Unburdened, Punishing Strike<br>**Out:** Punishing Strike, Press the Advantage | `dauntless_passive_burn_on_melee_hit` |
| 101 | Miraculous Resilience | Passive | `(1475, 2945)` | **In:** Miraculous Replenishment, Punishing Strike, Press the Advantage<br>**Out:** Press the Advantage | `dauntless_passive_resist_death` |
| 102 | Press the Advantage | Passive | `(1835, 2945)` | **In:** Conduit of His Will, Miraculous Resilience, Purifying Flame<br>**Out:** Miraculous Resilience | `dauntless_passive_rending_on_weakspot_hit` |
