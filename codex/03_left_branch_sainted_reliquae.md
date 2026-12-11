# Phase 3: Left Branch Deep Dive — Ranged, Faith Economy & *Sainted Reliquae* (25 Nodes)

> **Source Ground Truth:** Extracted from Patch `1.14.1` Lua scripts (`dauntless_tree.lua` v9, `dauntless_talents.lua`, `talent_settings_dauntless.lua`, `dauntless_buff_templates.lua`, and `player_unit_ability_extension.lua`), cross-referenced against community Auric/Havoc testing and official Fatshark forum feedback.

---

## 1. Branch Architecture & Pathing Rules

The Left Branch (`x < 835`, `y = 1445 → 2945`) comprises **25 nodes**:
- **8 Upper-Left Passives** (`y = 1445 → 1985`) leading into the Keystone
- **1 Keystone (*Sainted Reliquae*) + 6 Keystone Modifiers** (`y = 2090 → 2345`, containing 1 mutual-exclusion pair)
- **10 Deep-Left Passives** (`y = 2465 → 2945`) sitting **beneath** the Keystone

### Key Routing & Bypass Insights
1. **Direct Root Entry:** Connects directly from the Central Root via **Strength in Congregation** `(755, 1445)`.
2. **Outer Flanking Bypass Rails:** If you lock your Keystone to Middle (*God Emperor's Beacon*) or Right (*Auto-Chastise*), you can still reach **every single Deep-Left Passive** (`y = 2465 → 2945`) by routing around *Sainted Reliquae* along either:
   - **Far-Left Rail:** *Apostate Execution* `(395, 1985)` → *Sanctified Ammunition* `(395, 2465)`
   - **Inner-Left Rail:** *Sanctified Restoration* `(755, 1985)` → *Relentless Barrage* `(755, 2465)` *(also accessible sideways from Middle Branch's **Lethal Proximity** or **Shared Boon**!)*
3. **Cross-Melee Value ("Ranged" Nodes That Secretly Buff Melee):** Several nodes in this column do **not** filter for ranged attacks in Lua—specifically **Punishing Shot**, **Zealous Focus**, **Empowered by the Divine**, **Inspiring Piety**, and **Blessed are His Warriors** all apply at full strength to **melee builds**!

---

## 2. Upper-Left Passives (`y = 1445 → 1985` — 8 Nodes)

### [Node 1] Strength in Congregation
- **Lua Talent / Buff ID:** `dauntless_passive_toughness_share` · **Coords:** `(755, 1445)`
- **Connections:** **In:** Root → **Out:** *Punishing Shot*, *Emboldened by Persecution*, *Inspiring Aura* *(Middle Bridge)*
- **In-Game Tooltip:**
  > *For each Ally in Coherency, restore 1% Toughness every 1s. Allies in Coherency then restore Toughness equal to 50% of your benefit.*
- **Actual Code Effect & Hidden Mechanics:**
  - Server `interval_buff` ticking every **`1.0s`**. Counts `N = max(num_units_in_coherency - 1, 0)` (excludes yourself; requires at least `1` ally in Coherency to tick).
  - **Self Replenish:** `1% × N` Max Toughness/sec (**`1% / 2% / 3%` per sec** with `1 / 2 / 3` teammates in Coherency).
  - **Ally Share Replenish:** Every non-companion human/bot ally in Coherency (`not is_companion_unit` — explicitly ignores Arbites Cyber-Mastiffs) receives **`50%` of your total percentage** = **`0.5% / 1.0% / 1.5%` of THEIR Max Toughness/sec** with `1 / 2 / 3` allies in Coherency!
  - **Bypasses Combat Coherency Suppression:** Because it calls `Toughness.replenish_percentage` directly rather than modifying Coherency regen stats, **it continues regenerating Toughness at full speed even while enemies occupy your melee slots, while standing in fire/tox gas, or while carrying batteries/luggables**!

---

### [Node 2] Punishing Shot
- **Lua Talent / Buff ID:** `dauntless_passive_weakspot_toughness` · **Coords:** `(575, 1625)`
- **Connections:** **In:** *Strength in Congregation* → **Out:** *Zealous Focus*, *Sanctioned Slaughter*
- **In-Game Tooltip:**
  > *Weakspot kills restore 5% Toughness and grant 15% Toughness Damage Reduction for 8s.*
- **Actual Code Effect & Hidden Mechanics:**
  - **🔥 WORKS ON MELEE WEAKSPOT KILLS TOO!** Despite being named *"Punishing Shot"*, `check_proc_func` uses `CheckProcFunctions.on_weakspot_kill` with **zero ranged restriction**! A melee headshot kill restores **`5%` bonus Toughness** (on top of your base `5%` melee-kill recovery = **`10%` Max Toughness per melee weakspot kill**) AND activates/refreshes **`15%` TDR** (`toughness_damage_taken_multiplier = 0.85`, multiplicative with other TDR) for **`8.0s`**.

---

### [Node 3] Emboldened by Persecution
- **Lua Talent / Buff ID:** `dauntless_passive_ranged_kills_restore_toughness_over_time` · **Coords:** `(755, 1625)`
- **Connections:** **In:** *Strength in Congregation* → **Out:** *Sanctioned Slaughter*, *Shared Boon* *(Middle Bridge)*
- **In-Game Tooltip:**
  > *Ranged kills restore 15% Toughness over 3 seconds.*
- **Actual Code Effect & Hidden Mechanics:**
  - Generated via `_toughness_regen_over_time_on_proc_generator()` (`allow_proc_while_active = true`).
  - Restores **`5.0%` Max Toughness/sec** for **`3.0s`** (`15%` total) on any ranged weapon kill.
  - **Refresh Behavior:** Chain-killing multiple enemies with ranged attacks does **not** stack the `5%/s` regen speed vertically—instead, each kill resets the remaining duration/pool back to a fresh `15%` over `3.0s`.

---

### [Node 4] Zealous Focus
- **Lua Talent / Buff ID:** `dauntless_passive_increased_weakspot_damage` · **Coords:** `(455, 1805)`
- **Connections:** **In:** *Punishing Shot*, *Sanctioned Slaughter* ↔ **Out:** *Apostate Execution*, *Empowered by the Divine*, *Sanctioned Slaughter*
- **In-Game Tooltip:**
  > *+25% Weakspot Damage.*
- **Actual Code Effect & Hidden Mechanics:**
  - Grants permanent `stat_buffs.weakspot_damage = 0.25`.
  - **Applies to BOTH Melee and Ranged attacks.**
  - **Darktide Finesse Math Reminder:** Like all `+Weakspot Damage` stats in Darktide, `+25%` scales ONLY the **bonus finesse portion** of a weakspot hit (i.e., `WeakspotHit - BaseBodyHit`), not the entire hit total. For example, on a `1.5x` weakspot multiplier weapon, `+25%` weakspot damage raises total headshot damage from `1.50x → 1.625x` (`+8.3%` real total damage); on high-finesse weapons (`2.0x–2.5x` weakspot multiplier like Novitiate Blade, Revolver, or Stakethrower), it yields `+12.5% to +15%` real total damage.

---

### [Node 5] Sanctioned Slaughter
- **Lua Talent / Buff ID:** `dauntless_passive_ranged_dmg_on_elite_kill` · **Coords:** `(655, 1805)`
- **Connections:** **In:** *Punishing Shot*, *Emboldened by Persecution*, *Zealous Focus*, *Shared Boon* ↔ **Out:** *Zealous Focus*, *Empowered by the Divine*, *Sanctified Restoration*, *Shared Boon* *(Middle Bridge)*
- **In-Game Tooltip:**
  > *+15% Ranged Damage for 6s on Ranged Elite or Specialist kill.*
- **Actual Code Effect & Hidden Mechanics:**
  - `check_proc_func = CheckProcFunctions.on_elite_or_special_ranged_kill` (requires your **ranged attack** to land the killing blow on an Elite or Specialist; DoT ticks like Sanctification/Burn do not count as ranged hits).
  - Grants `stat_buffs.ranged_damage = 0.15` (`+15%` additive in the general damage bucket) for **`6.0s`** (`max_stacks = 1`, refreshes on kill).

---

### [Node 6] Apostate Execution
- **Lua Talent / Buff ID:** `dauntless_passive_elite_and_special_ranged_kills_increase_ability_resource_restored` · **Coords:** `(395, 1985)`
- **Connections:** **In:** *Zealous Focus*, *Empowered by the Divine* ↔ **Out:** *Sainted Reliquae*, *Empowered by the Divine*, *Sanctified Ammunition* *(Outer Bypass Rail)*
- **In-Game Tooltip:**
  > *Elite and Specialist Ranged Kills grant +50% Faith Regeneration for 5s.*
- **Actual Code Effect & Hidden Mechanics:**
  - Triggers on `on_elite_or_special_ranged_kill`, applying `combat_ability_resource_regen_modifier = 0.50` (`max_stacks = 1`, `refresh_duration_on_stack = true`) for **`5.0s`**.
  - Raises passive Faith regen by **`+0.5` Faith/sec** (`+2.5` net bonus Faith per full `5s` window; additive with Curio regen perks, *Inspiring Sacrifice.*, *Battlefield Meditation*, and *Blessed are His Warriors*).

---

### [Node 7] Empowered by the Divine
- **Lua Talent / Buff ID:** `dauntless_passive_strength_on_ability_used` · **Coords:** `(575, 1985)`
- **Connections:** **In:** *Zealous Focus*, *Sanctioned Slaughter*, *Apostate Execution*, *Sanctified Restoration* → **Out:** *Sainted Reliquae*, *Apostate Execution*, *Sanctified Restoration*
- **In-Game Tooltip:**
  > *+10% Strength for 10s when using an Act of Faith.*
- **Actual Code Effect & Hidden Mechanics:**
  - Triggers on `proc_events.on_ability_used`, granting `stat_buffs.power_level_modifier = 0.10` (`max_stacks = 1`, refreshes duration) for **`10.0s`**.
  - **What "Strength" (`power_level_modifier`) Actually Buffs:** Simultaneously increases **Damage, Stagger/Impact, AND Hit-Mass Cleave** across **melee, ranged, explosions, and active DoTs**!
  - **Trigger Note:** Requires casting an actual equipped **Act of Faith** (`on_ability_used`). Weapon Special Faith costs (Stakethrower *Bless*, Blade/Shield specials) and Double-Tag costs do **not** fire `on_ability_used` (though a `20`-Faith *Neural Whip* lash maintains 100% permanent uptime!).

---

### [Node 8] Sanctified Restoration
- **Lua Talent / Buff ID:** `dauntless_passive_sanctification_toughness` · **Coords:** `(755, 1985)`
- **Connections:** **In:** *Sanctioned Slaughter*, *Empowered by the Divine*, *Shared Boon*, *Lethal Proximity* → **Out:** *Sainted Reliquae*, *Empowered by the Divine*, *Relentless Barrage* *(Inner Bypass Rail)*, *Lethal Proximity* *(Middle Bridge)*
- **In-Game Tooltip:**
  > *Each second, replenish 1.5% Toughness for each nearby enemy affected by Sanctification or Burning, up to a maximum of 7.5%.*
- **Actual Code Effect & Hidden Mechanics:**
  - **Hidden Radius:** Queries enemies within **`12.5m`** (`range = 12.5`, omitted from tooltip!) every **`1.0s`**, restoring `1.5%` Max Toughness per qualifying enemy up to **`7.5%`/sec** (`5` enemies).
  - **⚠️ CRITICAL BURN-TYPE CODE QUIRK (`dauntless_buff_templates.lua` lines 1634–1635):**
    Instead of checking `enemy_buff_extension:has_keyword(keywords.burning)`, the code literally hardcodes:
    ```lua
    local has_holy = enemy_buff_extension and enemy_buff_extension:current_stacks("holy") > 0
    local has_burning = enemy_buff_extension and enemy_buff_extension:current_stacks("flamer_assault") > 0
    ```
    - **Works with:** All **Sanctification** (`"holy"`) sources AND standard Flamer/Hand Flamer/Mace/Purifying Flame burn (`"flamer_assault"`).
    - **FAILS to recognize:** **Meltagun's unique *"Melta Burn"* DoT** and **Psyker's Soulblaze (`"warp_fire"`)** unless those enemies *also* have Sanctification or `flamer_assault`!

---

## 3. Left Keystone: *Sainted Reliquae* & Its 6 Modifiers (`y = 2090 → 2345` — 7 Nodes)

### [Node 9] KEYSTONE: Sainted Reliquae
- **Lua Talent / Buff ID:** `dauntless_keystone_spell_slinger` · **Coords:** `(560, 2090)`
- **Mutual-Exclusion Lock:** `exclusive_group = "keystones"` *(Locks: **God Emperor's Beacon**, **Auto-Chastise**)*
- **Connections:** **In:** *Apostate Execution*, *Empowered by the Divine*, *Sanctified Restoration* → **Out:** *Sainted Fury*, *Echoes of Faith*
- **In-Game Tooltip:**
  > *Perform your Primary Act of Faith [F] to enter Attack Mode. While in Attack Mode, you and Allies in Coherency gain +10% Strength.*
  > *Perform your Secondary Act of Faith [G] to enter Defence Mode. While in Defence Mode, you and Allies in Coherency gain +20% Stamina Regeneration Speed and +15% Toughness Damage Reduction.*
- **Actual Code Mechanics (`dauntless_keystone_spell_slinger`):**
  1. **Infinite Stance Duration:** Modes have **no timer**! Once you cast an Act of Faith to enter **Attack Mode** (`power_level_modifier = +0.10`) or **Defence Mode** (`stamina_regeneration_modifier = +0.20`, `toughness_damage_taken_multiplier = 0.85`), **that Coherency aura stays active indefinitely for the rest of the mission** until you switch modes! *(At mission start before your 1st Act cast, `current_mode = nil`.)*
  2. **Unused Beta Setting:** `talent_settings.keystones.spell_slinger.defense_mode` contains `"toughness_replenish_modifier": 0.1`, which is **not** wired into `templates.dauntless_keystone_spell_slinger_defense_mode`—only the `+20%` Stamina Regen and `15%` TDR apply.
  3. **Multi-Novitiate Coherency Stacking:** Attack Mode, Defence Mode, and Tranquility Mode each have distinct `coherency_id` strings (`max_stacks = 1` per mode). Two Novitiates in Coherency running **different** active modes grant the team **both** auras at once!
  4. **⚠️ Keybinding & Slot-Order UI Quirk (Community & Forum Verified):**
     - `COMBAT_ABILITY_TYPE` (`F`) **always** triggers Attack Mode; `GRENADE_ABILITY_TYPE` (`G`) **always** triggers Defence Mode.
     - Note that *Neural Whip* hardcodes `target_slot = "slot_combat_ability"` (`F`), whereas when picking two slot-agnostic Acts of Faith, **the 1st Act you allocate in the talent tree binds to `F` (Attack Mode) and the 2nd binds to `G` (Defence Mode)**. Un-allocate and re-allocate them in reverse order if you want to swap which Act triggers Attack vs. Defence Mode!
     - If you only equip **1 Act of Faith** (`F`), you permanently lock into Attack Mode (or bounce between Attack Mode and Tranquility Mode if running *Battlefield Meditation*), and can never enter Defence Mode.

---

### Sainted Reliquae Keystone Modifiers (6 Nodes — 1 Lock Pair)

| # | Modifier Name & Lua ID | Coords & Locks | In-Game Tooltip | Actual Code Math & Hidden Interactions |
| :---: | :--- | :---: | :--- | :--- |
| **10** | **Sainted Fury**<br>`dauntless_keystone_spell_slinger_improved_attack_mode` | `(485, 2225)`<br>No Lock | *While in Attack Mode, you and Allies in Coherency deal +15% Damage to Captains and Monstrosities. While in Defence Mode, you and Allies in Coherency take -33% Damage from Captains and Monstrosities.* | Adds a secondary Coherency buff (`max_stacks = 1`):<br>• **Attack Mode:** `damage_vs_captains = +0.15`, `damage_vs_monsters = +0.15` (additive in the target-damage bucket, multiplying against Attack Mode's `+10%` Strength!).<br>• **Defence Mode:** `captain_damage_taken_multiplier = 0.67`, `monster_damage_taken_multiplier = 0.67` (**`-33%` damage taken to BOTH Toughness and Health** from Plague Ogryn, Chaos Spawn, Beast of Nurgle, Daemonhost, Captains, and Karnak Twins!).<br>• **Hidden Rule:** **Not** doubled by *Empowerment Through Repetition*. |
| **11** | **Revered Reliquae**<br>`dauntless_keystone_spell_slinger_extra_ability_resource` | `(575, 2225)`<br>No Lock | *+50 Faith.* | Permanently adds `combat_ability_max_resource = +50` (`100 → 150` Max Faith; `200` if paired with *Path of the Reliquarius*). Lets you bank multiple high-cost Acts (e.g., *Icon of Purity* [100] + *Auto-Broadcaster* [50]) and increases `%`-based Faith restores (*Unshakeable Faith*'s `1%` becomes `1.5` Faith/hit). *(Unlocked sideways via Sainted Fury or Echoes of Faith.)* |
| **12** | **Echoes of Faith**<br>`dauntless_keystone_spell_slinger_lingering_modes` | `(665, 2225)`<br>No Lock | *The effects of each mode lingers for 10s after switching.* | When leaving a mode, delays removing all of that mode's Coherency buffs (including *Sainted Fury* **and** any remaining *Empowerment Through Repetition* bonus!) for **`10.0s`**. Cycling `F → G` lets you maintain **100% simultaneous Attack Mode + Defence Mode** uptime! Switching back into a mode before its `10s` linger expires seamlessly cancels the expiry timer. |
| **13** | **Empowerment Through Repetition**<br>`dauntless_keystone_spell_slinger_empowered_modes` | `(485, 2345)`<br>**Locks:** *Battlefield Meditation* | *Performing the same Act of Faith a second time will double the effect granted for 10 seconds.* | Casting `F` while already in Attack Mode (or `G` while already in Defence Mode) adds `_empower_increase` to Coherency for **`10.0s`** (refreshes on repeat casts):<br>• **Empowered Attack Mode:** `+10% + 10%` = **`+20%` Team Strength**.<br>• **Empowered Defence Mode:** `+20% + 20%` = **`+40%` Stamina Regen**, and **`0.85 × 0.85 = 0.7225` (`27.75%` TDR, multiplicative—not `30%`!)**.<br>• **⚠️ Two Important Limits:** (1) Does **not** double *Sainted Fury* (`+15%` / `-33%` boss modifiers stay unchanged); (2) Because `new_mode == nil`, empowering the **same** mode does **not** trigger *Deafening Oratory*'s shout! |
| **14** | **Deafening Oratory**<br>`dauntless_keystone_spell_slinger_shout_on_trigger` | `(575, 2345)`<br>No Lock | *When switching mode, shout and stagger nearby Enemies.* | Fires `ShoutAbility.execute` (`dauntless_spell_slinger_shout`, **`5.0m` radius** 360° stagger pulse) whenever `new_mode ~= nil` (entering your 1st mode or switching to a *different* mode).<br>• **Hidden Internal Cooldown:** Has a **`5.0s` cooldown** (`shout_cooldown = 5`, shown as a 5s HUD icon). Rapidly toggling `F → G` within `< 5s` will skip the 2nd shout! |
| **15** | **Battlefield Meditation**<br>`dauntless_keystone_spell_slinger_tranquility_mode` | `(665, 2345)`<br>**Locks:** *Empowerment Through Repetition* | *Performing the same Act of Faith a second time will instead enter Tranquility Mode. While in Tranquility Mode, you and Allies in Coherency gain 15% Ability Cooldown Reduction or Faith Regeneration Speed.* | Casting `F` twice in a row (or `G` twice in a row) transitions you into a 3rd permanent Coherency stance: **Tranquility Mode** (`combat_ability_resource_regen_modifier = +0.15`).<br>• **True Cooldown Math (`player_unit_ability_extension.lua`):** Grants **`+15%` Recharge Speed** (`1.15x` tick rate) to Novitiate Faith (`+0.15` Faith/s) AND all allied classes' Combat Ability cooldowns (`BaseCooldown / 1.15` = **`13.04%` effective Cooldown Reduction**).<br>• **Synergy:** Counts as a true mode switch (`new_mode = tranquility_mode`), so it **does** proc *Deafening Oratory*'s 5m stagger shout and leaves a `10s` lingering buff with *Echoes of Faith*! *(Note: Casting the same Act a 3rd time while already in Tranquility Mode switches you back into Attack/Defence Mode!)* |

---

## 4. Deep-Left Passives (`y = 2465 → 2945` — 10 Nodes)

### [Node 16] Sanctified Ammunition
- **Lua Talent / Buff ID:** `dauntless_passive_increased_ammo_reserve` · **Coords:** `(395, 2465)` *(Left Bypass Rail)*
- **Connections:** **In:** *Apostate Execution*, *Inspiring Piety* ↔ **Out:** *Inspiring Piety*, *Protection Through Persecution*, *Purge the Unclean*
- **In-Game Tooltip:**
  > *+25% Ammo Reserve.*
- **Actual Code Effect & Hidden Mechanics:**
  - `stat_buffs.ammo_reserve_capacity = 0.25`. Increases max reserve ammo by `+25%` (which also proportionally increases ammo restored from Small Ammo Tins [`15%` of total] and Big Ammo Bags [`50%` of total]!). Vital for low-reserve powerhouses like the **Meltagun**, **Bolter**, and **Condemnor Stakethrower**.

---

### [Node 17] Inspiring Piety
- **Lua Talent / Buff ID:** `dauntless_passive_ally_ranged_on_ability` · **Coords:** `(575, 2465)`
- **Connections:** **In:** *Empowerment Through Repetition*, *Deafening Oratory*, *Battlefield Meditation*, *Sanctified Ammunition*, *Relentless Barrage* → **Out:** *Sanctified Ammunition*, *Relentless Barrage*, *Protection Through Persecution*, *Beatific Ballistics*
- **In-Game Tooltip:**
  > *Using an Act of Faith grants +5% Movement Speed and +15% Damage to you and Allies in Coherency for 10s.*
- **Actual Code Effect & Hidden Mechanics:**
  - Despite its internal codename (`ally_ranged_on_ability`) and a cut beta setting (`reload_speed = 0.15`, unused in the live buff), the actual buff grants **`stat_buffs.damage = 0.15` (+15% ALL Damage — Melee, Ranged, Explosions, AND DoTs!)** plus **`+5%` Movement Speed** for **`10.0s`** (`max_stacks = 1`, refreshes on cast).
  - **Sticky Snapshot Advantage:** Unlike Coherency auras that vanish when a teammate steps out of `8m`, `proc_func` applies an independent `10s` timed buff directly onto every non-companion operative in Coherency at the moment of cast—**teammates keep the `+15%` Damage & `+5%` Move Speed for the full `10s` even if they immediately charge out of Coherency**!

---

### [Node 18] Relentless Barrage
- **Lua Talent / Buff ID:** `dauntless_passive_cleave_ranged_reload` · **Coords:** `(755, 2465)` *(Inner Bypass Rail)*
- **Connections:** **In:** *Sanctified Restoration*, *Inspiring Piety* ↔ **Out:** *Inspiring Piety*, *Beatific Ballistics*, *Vital Ruin*
- **In-Game Tooltip:**
  > *+25% Ranged Cleave. Hitting 2 or more targets with the same Ranged Attack grants +5% Reload Speed for your next Reload. Stacking 5 times.*
- **Actual Code Effect & Hidden Mechanics:**
  - Permanent `+25%` Ranged Hit-Mass Cleave (`ranged_max_hit_mass_attack_modifier = 0.25`).
  - Tracks hits between `on_shoot_start` and `on_shoot_finish`: hitting `≥ 2` enemies in a single trigger event (piercing bolt/stake, shotgun spread, melta blast, or flamer puff) grants `1` stack of `+5%` Reload Speed (max `5` stacks = **`+25%` Reload Speed**; max `1` stack gained per shot).
  - **Smart Reload Retention (`conditional_exit_func`):** Stacks have **infinite duration** until you reload, and are only removed **after** the reload state completes (`not is_reloading` across `reload_state`, `reload_shotgun`, and `ranged_load_special`), ensuring staged reloads and shell-by-shell shotgun reloads benefit across the entire reload sequence!

---

### [Node 19] Protection Through Persecution
- **Lua Talent / Buff ID:** `dauntless_passive_ranged_specials_and_elite_kills_give_tdr` · **Coords:** `(485, 2585)`
- **Connections:** **In:** *Sanctified Ammunition*, *Inspiring Piety*, *Beatific Ballistics* ↔ **Out:** *Beatific Ballistics*, *Path of the Reliquarius*, *Blessed are His Warriors*
- **In-Game Tooltip:**
  > *Ranged Elite and Specialist Kills grant +1% Toughness Damage Reduction, stacking 20 times. Becoming knocked down or incapacitated resets all stacks.*
- **Actual Code Effect & Hidden Mechanics:**
  - **Linear Additive-Stepped TDR:** Unlike separate TDR buffs that suffer diminishing returns when multiplied together (`1 - 0.99^20 = 18.2%`), `stepped_stat_buffs` precomputes `1 - (0.01 × stacks)`, granting a **true `20.0%` TDR (`multiplier = 0.80`) at `20` stacks** that lasts indefinitely!
  - **⚠️ Strict Reset Condition (`PlayerUnitStatus.requires_help`):** Look out—`update_func` checks `PlayerUnitStatus.requires_help(character_state_component)` every frame! You lose all `20` stacks **not only** if knocked down, **but also the instant you are Trapper-netted, Pox-Hound pounced, ledge-hung, or grabbed by a Mutant / Chaos Spawn / Beast of Nurgle**! *(Pair with **Shield of Aversion**'s `undisableable` keyword in dense specialist waves to protect your 20 stacks!)*

---

### [Node 20] Beatific Ballistics
- **Lua Talent / Buff ID:** `dauntless_passive_ranged_holy_debuff` · **Coords:** `(665, 2585)`
- **Connections:** **In:** *Inspiring Piety*, *Relentless Barrage*, *Protection Through Persecution* ↔ **Out:** *Protection Through Persecution*, *Path of the Reliquarius*, *Unstoppable Crusader*
- **In-Game Tooltip:**
  > *After spending 10 or more Faith at one time your Ranged Weapon becomes blessed for 8s. While blessed, Close Ranged Hits Smite the enemy with between 1 and 4 Stacks of Sanctification, based on ammo used compared to clip size, max stacks at 25%. Can only apply up to 12 stacks.*
- **Actual Code Effect & Hidden Mechanics:**
  - **🔥 PROCS ON WEAPON SPECIALS & PASSIVE FAITH COSTS (NOT JUST ACTS OF FAITH!):**
    Listens to `proc_events.on_combat_ability_resource_consumed` with `actual_resource_consumed >= 10`! That means **all of the following trigger the 8s Ranged Blessing**:
    - Any Act of Faith (`20–100` Faith)
    - **Condemnor Stakethrower Special (*Bless*): `15` Faith**
    - **Novitiate Blade / Blade & Shield Specials (*Blessed Blade* / *Blessed Shield*): `20` Faith**
    - **Accusing Oratory (Double-Tag): `25` Faith**
    - **My Faith is Unbreakable (Blocking an Unblockable): `10` Faith** *(Note: Uncorruptable's `5` Faith tick is `< 10`, so it won't trigger it.)*
  - **Close Range & Multi-Pellet Guard:** Strictly requires hit distance **`≤ 12.5m`** (`DamageSettings.ranged_close_squared`). Records `hit_units[hit_unit] = true` per `on_ammo_consumed` event so multi-pellet shotguns only apply stacks once per enemy per shot.
  - **Exact Stack Formula:**
    $$\text{stacks} = \text{round}\!\left(1 + 3 \times \text{clamp}_{0,1}\!\left(\frac{\text{ammo\_used}}{\text{max\_clip} \times 0.25}\right)\right)$$
    - `1`-ammo shot in a `≥ 20`-round mag (`≤ 5%` clip): **`1–2` stacks/hit**
    - Any weapon spending `≥ 25%` of its magazine per shot (e.g., **Meltagun** [`≤ 4`–`5` mag or alt-fire], **Double-Barrel / Low-Clip Shotguns**, **Revolver**, **Stakethrower**): **`4` stacks/hit**!
    - Caps at **`12` Sanctification stacks** applied by this talent (at `12` stacks it refreshes duration; if target already has `> 12` stacks from another source, it neither adds nor refreshes).

---

### [Node 21] Path of the Reliquarius
- **Lua Talent / Buff ID:** `dauntless_keystone_increased_ability_resource` · **Coords:** `(575, 2705)`
- **Connections:** **In:** *Protection Through Persecution*, *Beatific Ballistics* → **Out:** *Blessed are His Warriors*, *Unstoppable Crusader*
- **In-Game Tooltip:**
  > *+50 Faith.*
- **Actual Code Effect & Hidden Mechanics:**
  - Adds `combat_ability_max_resource = +50` (`100 → 150` Max Faith).
  - **Stacks Additively with *Revered Reliquae*:** Taking both grants **`200` Max Faith**, letting you drop **two consecutive *Icons of Purity*** (`100 × 2`), four *Auto-Broadcasters*, or **ten consecutive *Neural Whip* lashes** from full pool!

---

### [Node 22] Blessed are His Warriors
- **Lua Talent / Buff ID:** `dauntless_passive_monster_faith` · **Coords:** `(485, 2825)`
- **Connections:** **In:** *Protection Through Persecution*, *Path of the Reliquarius*, *Unstoppable Crusader* ↔ **Out:** *Unstoppable Crusader*, *Purge the Unclean*
- **In-Game Tooltip:**
  > *Hits on Elites, Monstrosities, and Captains grant +35% Faith generation for 8s.*
- **Actual Code Effect & Hidden Mechanics:**
  - **🔥 WORKS ON MELEE, RANGED, WHIP, AND GRENADE HITS!** `CheckProcFunctions.on_elite_or_monster_or_captain_hit` triggers on **any hit** (even blocked/shielded or melee hits, no kill required!) against any Elite, Monstrosity, or Captain/Twin.
  - Grants `combat_ability_resource_regen_modifier = +0.35` (`+0.35` Faith/sec, `max_stacks = 1`, refreshes `8.0s` duration) — essentially **100% permanent `+35%` Faith Regen uptime** during any Auric/Havoc engagement!

---

### [Node 23] Unstoppable Crusader
- **Lua Talent / Buff ID:** `dauntless_passive_suppression_immune` · **Coords:** `(665, 2825)`
- **Connections:** **In:** *Beatific Ballistics*, *Path of the Reliquarius*, *Blessed are His Warriors* ↔ **Out:** *Blessed are His Warriors*, *Vital Ruin*
- **In-Game Tooltip:**
  > *Gain Suppression Immunity. On taking Ranged Damage, gain 15% Toughness Damage Reduction for 8s.*
- **Actual Code Effect & Hidden Mechanics:**
  - Permanently grants `keywords.suppression_immune` (zero weapon sway / screen shake under Gunner or Reaper fire, freeing up weapon blessing slots like *Stripped Down* / *Terrifying Barrage*).
  - Taking **any** Ranged damage (`damage_amount > 0 OR toughness_damage_amount > 0`) activates/refreshes **`15%` TDR** (`0.85x` multiplicative) for **`8.0s`**. *(Applies immediately on the next shot after the opening grazing pellet.)*

---

### [Node 24] Purge the Unclean
- **Lua Talent / Buff ID:** `dauntless_passive_ranged_damage_on_elites_monsters_captains` · **Coords:** `(395, 2945)`
- **Connections:** **In:** *Sanctified Ammunition*, *Blessed are His Warriors*, *Vital Ruin* ↔ **Out:** *Vital Ruin*
- **In-Game Tooltip:**
  > *Increase Ranged Damage vs Elites, Captains and Monstrosities by +20%.*
- **Actual Code Effect & Hidden Mechanics:**
  - Permanently grants `ranged_damage_vs_elites = +0.20`, `ranged_damage_vs_captains = +0.20`, and `ranged_damage_vs_monsters = +0.20`.
  - Additive with weapon perks (`+25% Damage vs Unyielding / Carapace / Flak / Elites`) and *Sainted Fury*'s `+15%` vs Monsters/Captains, and **multiplicative** against Strength (`power_level_modifier` from *Sainted Reliquae* / *Empowered by the Divine*) and enemy debuffs (*Fear The God-Emperor* `+30%`)!

---

### [Node 25] Vital Ruin
- **Lua Talent / Buff ID:** `dauntless_passive_ranged_damage_for_current_health` · **Coords:** `(755, 2945)`
- **Connections:** **In:** *Relentless Barrage*, *Unstoppable Crusader*, *Purge the Unclean* ↔ **Out:** *Purge the Unclean*
- **In-Game Tooltip:**
  > *+2% Ranged Damage for every 10 Current Health, up to +20%.*
- **Actual Code Effect & Hidden Mechanics:**
  - **🔥 MASSIVE BUFFER AT BASE `200` HP (`100 HP` = Full Bonus!):**
    `update_func` computes `stacks = clamp(floor(current_health / 10), 0, 10)` (`+2%` `ranged_damage` per stack).
    Because the Sisters Novitiate has **`200` Base Max Health** (and up to `260+` with Health Curios), **you reach the maximum `10` stacks (`+20%` Ranged Damage) at just `100` Current Health**!
    - From **`100 HP → 200+ HP`**, you retain the **entire `+20%` Ranged Damage bonus** even if half your Health bar is missing or corrupted!
    - Below `100 HP`, you only lose `2%` Ranged Damage per `10 HP` lost below `100` (e.g., at `75 HP` you still get `+14%`).
    - Reads real green `current_health()` only (Gilded Health does not count toward stacks; drops to `0` stacks while knocked down).

---

## 5. Summary Cheat-Sheet: Left-Branch Hidden Synergies & Gotchas

| Talent | Verdict / Tier | Must-Know Code Truth |
| :--- | :---: | :--- |
| **Vital Ruin** | **S-Tier Ranged** | Caps `+20%` Ranged Damage at **`100` Current HP**—you can lose half your `200` HP bar and lose **0%** damage! |
| **Inspiring Piety** | **S-Tier Hybrid/Team** | Buffs **`+15%` ALL Damage (Melee + Ranged + DoT)** + `+5%` Move Speed for `10s`, and sticks on allies even after leaving Coherency. |
| **Punishing Shot** | **S-Tier Hybrid** | Secretly procs on **Melee Weakspot Kills** too (`+5%` extra Toughness + `15%` TDR for `8s`). |
| **Strength in Congregation** | **A+ Sustain** | Ticks `1–3%/s` self + `0.5–1.5%/s` team Toughness **even in melee combat, fire, gas, or while carrying luggables**. |
| **Sainted Reliquae + Echoes** | **S-Tier Team Anchor** | Modes are **infinite duration**; `F` vs `G` depends on tree equip order; *Empowerment* gives `27.75%` TDR & doesn't double *Sainted Fury*. |
| **Protection Through Persecution** | **A-Tier (Watch Nets!)** | True linear **`20%` permanent TDR**—but **Trapper nets, Hound pounces, and Mutant grabs** (`requires_help`) wipe all 20 stacks! |
| **Sanctified Restoration** | **B+ (Weapon Caveat)** | `12.5m` radius; hardcodes `"flamer_assault"` + `"holy"`, so **Melta Burn alone does NOT count**! |
| **Beatific Ballistics** | **A-Tier Stakethrower/Melta** | Procs off **weapon special Faith costs** (`≥ 10` Faith, e.g., Stakethrower *Bless*), applying up to `4` Sanctification stacks/shot within `12.5m`. |
