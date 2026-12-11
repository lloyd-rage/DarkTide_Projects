# Sisters Novitiate (*Adepta Sororitas* / `dauntless`) — Complete Code-Verified Skill Tree Codex

> **Patch Version:** `Warhammer 40,000: Darktide` Patch `1.14.1` (`dauntless_tree.lua` v9 — **102 Nodes**, matched 100% against decompiled Lua scripts and official English localization).

---

## Codex Chapters

1. **[01_tree_map.md](file:///c:/Users/fuzzi/OneDrive/Desktop/Port%20In/novitiate_codex/01_tree_map.md) — Tree Topology, Routing Rules & 102-Node Code Index**
   - 30-point budget rules (`0` generic filler stat-tax nodes; `min_points_spent = 0`), all 5 mutual-exclusion lock groups, cross-branch bridge coordinates, outer Keystone bypass rails, and complete 102-node Lua symbol table.
2. **[02_acts_of_faith_and_core.md](file:///c:/Users/fuzzi/OneDrive/Desktop/Port%20In/novitiate_codex/02_acts_of_faith_and_core.md) — Base Stats, *Stirring Rhetoric* Aura, Faith, Sanctification & Upper Wheel (26 Nodes)**
   - Base kit (`200` HP, `125` Toughness, `2` Stamina), innate map-wide `+1` Wound + Coherency `20%` damage-recuperation aura, **Sanctification (`templates.holy`)** `200`-cap & `keywords.burning` math, Gilded Health decay, and all **6 Acts of Faith + 19 Modifiers**.
3. **[03_left_branch_sainted_reliquae.md](file:///c:/Users/fuzzi/OneDrive/Desktop/Port%20In/novitiate_codex/03_left_branch_sainted_reliquae.md) — Left Branch: Ranged, Faith Economy & *Sainted Reliquae* (25 Nodes)**
   - Node-by-node breakdown of all Left passives, hidden melee-compatible "ranged" talents, and the ***Sainted Reliquae*** (`spell_slinger`) infinite-duration Coherency stance Keystone + 6 modifiers.
4. **[04_middle_branch_beacon.md](file:///c:/Users/fuzzi/OneDrive/Desktop/Port%20In/novitiate_codex/04_middle_branch_beacon.md) — Middle Branch: Tanking, Blocking, DR Pipeline & *God Emperor's Beacon* (25 Nodes)**
   - The 4-stage Sisters Novitiate Damage Reduction pipeline, block-unblockable rules, Double-Tag Taunt, Corruption/Revive loops, and ***God Emperor's Beacon*** (`radiance`) + 6 modifiers.
5. **[05_right_branch_auto_chastise.md](file:///c:/Users/fuzzi/OneDrive/Desktop/Port%20In/novitiate_codex/05_right_branch_auto_chastise.md) — Right Branch: Melee Aggression, Sustain & *Auto-Chastise* (26 Nodes)**
   - Node-by-node breakdown of all Right passives, Faith-vs-Missing-Faith scaling, Borrowed-Time death prevention, magazine auto-reloading, and ***Auto-Chastise*** + 6 modifiers.

---

## Master Reference: Every Confirmed Lua Code Bug, Undocumented Buff & Hidden Cap

### A. Confirmed Lua Code Bugs & Tooltip Traps (Patch `1.14.1`)

| Node / Mechanic | What the Tooltip Claims | What the Lua Code Actually Does | Source Script |
| :--- | :--- | :--- | :--- |
| **Shield of Aversion**<br>*(Act of Faith)* | *"You and all Allies within 12.5m of you take 75% less Damage..."* | Checks `dot >= -0.1` (`191.5°` forward arc)—**teammates standing in the `168.5°` arc behind your back receive NOTHING**, even at 1m distance! Always look toward allies when casting. | `action_dauntless_prayer.lua:116` |
| **Unshakeable Faith**<br>*(Shield of Aversion Mod)* | *"When you or an Ally is attacked... immediately regenerate 1% Faith."* | Attached strictly as a personal `proc_buff` on **you** with zero ally event forwarding—**attacks hitting protected Allies restore `0%` Faith** (only hits on *you* restore `1%` up to `30%`). | `dauntless_buff_templates.lua:714` |
| **Chirurgeon's Tools** vs.<br>**Unkillable** | Injecting an ally grants Gilded Health; *Unkillable* procs when an ally is revived. | **Undocumented Feature:** Injecting a downed/netted/ledge-hanging ally sets `force_assist = true` for an **instant `0s` revive/rescue** (`50` Gilded HP; + `5m` **AoE multi-revive** with *Miraculous Recovery*!).<br>**Bug:** `force_assist` skips `on_ally_assist_done`, so **it FAILS to proc *Unkillable* (`+25` Faith / 6s Unkillable)**. | `dauntless_syringe.lua:51` |
| **Blessed Salve**<br>*(Chirurgeon's Tools Mod)* | *"Heals 40 Corruption from all recipients' current Wounds over 8s."* | Even though **you** receive `25` Gilded Health as a recipient, `on_target_hit_func` explicitly skips `player_unit`—**you NEVER cleanse Corruption on yourself**. | `dauntless_syringe.lua:103,125` |
| **Auto-Chastise** vs.<br>**Pious Mantra / Miraculous Resilience** | *Auto-Chastise* absorbs `25%–45%` HP damage; *Pious Mantra* / *Miraculous Resilience* reduce Faith costs (`-12%` to `-32%`). | `_calculate_ability_resource_absorbed_damage` calls `consume_ability_resource` *without* `ignore_stat_buffs` and computes `damage_absorbed = actual_consumed / 0.5`—**Faith Cost Reduction shrinks your actual HP-damage absorption % by `-15%` to `-32%` even at full Faith!** (Also discounts `10`/`15`-Faith spends below `>= 10` / `>= 15` proc thresholds!) | `damage_taken_calculation.lua:43` |
| **Purifying Flame**<br>*(Right Passive)* | *"Melee hits apply 1 stacks of Burn, up to 12 stacks."* | Passes `template_context.player` (`Player` table) instead of `template_context.unit` (`Unit`) as `owner_unit` on `"flamer_assault"`—**Burn DoT ticks do not scale with your Strength/Rending buffs and DoT-only kills fail to credit `on_kill` procs**. | `dauntless_buff_templates.lua:1746` |
| **Sanctified Restoration** & **Revitalising Aura** | Triggers off enemies affected by *"Sanctification or Burning"*. | Hardcode `current_stacks("flamer_assault") > 0` instead of `has_keyword(keywords.burning)`, so **Meltagun's Melta Burn and Psyker's Soulblaze do NOT count** (unlike *Sanctified Protection* & *Divine Weapon*, which properly check `keywords.burning`). | `dauntless_buff_templates.lua:1278,1635` |
| **Chastising Neural Whip** & **Pin-Point Lash** | Adds `8` Sanctification or `6` Bleed *"instead of being shocked"*. | `self._buff_to_apply` completely overwrites `shocked_buff_template`, stripping Neural Whip's signature **`2.0s` sticky Electrocution stun** against Ragers/Crushers. *(Also line 346 has a dead-code `3m` 360° point-blank check.)* | `action_dauntless_whip.lua:106,346` |

---

### B. Undocumented Hidden Buffs & Flat-Threshold Cap Breakpoints

| Node / Mechanic | Hidden Code Advantage |
| :--- | :--- |
| **Expert Duellist** `(935, 2465)` | **Completely omits from its tooltip that EVERY block (melee or shield-blocked gunfire) restores `5%` Max Toughness—even at `0` stacks!** |
| **God Emperor's Beacon + Reverberations of Faith** | Ranged staggers & pushes build Radiance stacks; Radiate secretly grants **`+50%` Ranged Cleave**; and *Reverberations of Faith* (`25%` DR / `+37.5%` Faith Regen for `8s`) is a separate buff that **stacks with newly rebuilt Radiance stacks up to `43.75%` All-Damage DR and `+75%` Faith Regen**! |
| **Vital Ruin** `(755, 2945)` | `+2%` Ranged Damage per `10` Current HP caps at `10` stacks = **`100` HP** out of `200` base HP (**full `+20%` Ranged Damage anywhere between `100–200+` HP**!). |
| **Blessed Swiftness** `(1575, 1805)` | `+2.5%` **Global Attack Speed (Melee + Ranged)** per `10` Faith caps at `5` stacks = **`50` flat Faith** (**full `+12.5%` Attack Speed anywhere between `50–200` Faith**!). |
| **Shield of Faith** `(1295, 2945)` | `2%` All-Damage DR per `10` Faith caps at `10` stacks = **`100` flat Faith** (at `150–200` Max Faith, spending `50–100` Faith loses **`0%` DR**!). |
| **Path of the Penitent** `(1655, 2705)` | Grants **`+25%` Faith Regen even at 100% Full HP**, scaling up to **`+75%`** with missing/corrupted/Grimoire HP. |
| **Restored by Violence** `(1475, 1445)` | Works on **both Melee AND Ranged hits** (`4% + 3% + 2% + 1%` = up to **`10%` Toughness per swing or shot**, zero kills required). |
| **Punishing Shot / Inspiring Piety / Blessed are His Warriors** | Left-branch nodes that secretly work at 100% strength on **Melee** (*Punishing Shot* procs on melee headshots; *Inspiring Piety* buffs `+15%` ALL damage & sticks outside Coherency; *Blessed are His Warriors* procs on melee hits). |
| **Stirring Rhetoric (Innate Aura)** | Its **`+1` Max Wound** is applied **map-wide on spawn** (not Coherency-bound; human players only), while its `20%` Health-damage HoT (`16s`) uses Coherency. |
| **Auto-Broadcaster** `(1237, 602)` | Freezes its `10s` expiry timer whenever ≥ 1 enemy is inside its `12.5m × 6m` corridor and fires a bonus pulse on despawn (**up to `9` pulses total**). |
| **Sanctification (`templates.holy`)** | Carries **`buff_keywords.burning`** (activating `+Damage/Rending vs Burning`!), penetrates Bulwark shields, stacks extend duration (`1` stack = `1s`, max `20s`), and ticks for `2.5%` current HP/sec clamped at `200` (`≥ 8,000` enemy HP). |
