# Phase 5: Right Branch Deep Dive — Melee Aggression, Sustain & *Auto-Chastise* (26 Nodes)

> **Source Ground Truth:** Extracted from Patch `1.14.1` Lua scripts (`dauntless_tree.lua` v9, `dauntless_talents.lua`, `talent_settings_dauntless.lua`, `dauntless_buff_templates.lua`, `weapon_buff_templates.lua`, `damage_taken_calculation.lua`, and `player_unit_ability_extension.lua`), cross-referenced against community Auric/Havoc testing.

---

## 1. Branch Architecture & Routing Rules

The Right Branch (`x > 1365`, `y = 1445 → 2945`) comprises **26 nodes**:
- **9 Upper-Right Passives** (`y = 1445 → 1985`) building melee output, Toughness-on-hit, and Faith dynamics
- **1 Keystone (*Auto-Chastise*) + 6 Keystone Modifiers** (`y = 2090 → 2345`, containing **0 hard `exclusive_group` locks**!)
- **10 Deep-Right Passives** (`y = 2465 → 2945`) providing Stun Immunity, Rending, Death-Prevention, Burn-on-hit, and magazine auto-reload

### Key Routing & Bypass Insights
1. **Direct Root Entry:** Connects directly downward from the Central Root via **Restored by Violence** `(1475, 1445)`.
2. **Outer Flanking Bypass Rails:** Builds running *Sainted Reliquae* or *God Emperor's Beacon* can still reach **every Deep-Right Passive** (`y = 2465 → 2945`, such as *Unshakeable Belief*, *Miraculous Replenishment*, *Unburdened*, *Path of the Penitent*, and *Miraculous Resilience*) without touching *Auto-Chastise* via:
   - **Inner-Right Bypass Rail:** *Might of the Ecclesiarchy* `(1475, 1985)` → *Miraculous Replenishment* `(1475, 2465)` *(directly accessible sideways from Middle Branch's **Sanctified Punishment**!)*
   - **Far-Right Bypass Rail:** *Ardent Vengeance* `(1835, 1985)` → *Conduit of His Will* `(1835, 2465)`

---

## 2. Upper-Right Passives (`y = 1445 → 1985` — 9 Nodes)

### [Node 1] Restored by Violence
- **Lua Talent / Buff ID:** `dauntless_passive_toughness_on_hit` · **Coords:** `(1475, 1445)`
- **Connections:** **In:** Root → **Out:** *Driven by Faith*, *Hammer Blows*, *Effort Brings Reward* *(Middle Bridge)*
- **In-Game Tooltip:**
  > *Hits restore 4% Toughness. For each sequential target hit by the same attack, restore 1% less Toughness.*
- **Actual Code Effect & Hidden Mechanics:**
  - **🔥 WORKS ON RANGED HITS TOO (NOT JUST MELEE!):**
    Line 99 of `dauntless_buff_templates.lua` checks `return is_ranged_hit or is_melee_hit`, and resets its counter on **both `on_sweep_start` AND `on_shoot_start`**!
  - **Exact Toughness Per Swing / Shot:**
    - 1st unique target hit: **`4%`**
    - 2nd unique target hit: **`3%`** (`7%` cumulative)
    - 3rd unique target hit: **`2%`** (`9%` cumulative)
    - 4th unique target hit: **`1%`** (**`10.0%` Max Toughness total per cleaving melee swing, shotgun blast, melta beam, or piercing bolt!**)
    - 5th+ target hit: `0%`. Tracks `hit_targets[hit_unit] = true` per swing/shot so multi-pellet shotgun blasts don't double-count a single enemy, while **requiring zero kills** (giving a guaranteed `4%` Toughness on every single hit in a 1v1 Monstrosity or Crusher duel!).

---

### [Node 2] Driven by Faith
- **Lua Talent / Buff ID:** `dauntless_passive_melee_hits_dmg` · **Coords:** `(1475, 1625)`
- **Connections:** **In:** *Restored by Violence* → **Out:** *Righteous Fury*, *Blessed Swiftness*
- **In-Game Tooltip:**
  > *Melee Hits grant +3% Melee Damage for 8s, stacking 5 times.*
- **Actual Code Effect & Hidden Mechanics:**
  - `CheckProcFunctions.on_melee_hit` adds `1` stack of `stat_buffs.melee_damage = 0.03` per enemy hit (`max_stacks = 5` = **`+15%` Melee Damage** for **`8.0s`**, `refresh_duration_on_stack = true`).
  - Because `on_hit` fires per target struck, **one horizontal cleave hitting 5 poxwalkers instantly caps all `5` stacks (`+15%` Melee Damage)**!

---

### [Node 3] Hammer Blows
- **Lua Talent / Buff ID:** `dauntless_passive_heavy_attacks_increases_heavy_attacks_damage` · **Coords:** `(1655, 1625)`
- **Connections:** **In:** *Restored by Violence* → **Out:** *Blessed Swiftness*, *Fleet of Foot*
- **In-Game Tooltip:**
  > *Heavy Attacks increase Heavy Attack Strength by +3% for 5s, stacking 4 times.*
- **Actual Code Effect & Hidden Mechanics:**
  - Triggers on `CheckProcFunctions.on_heavy_hit`, granting **`stat_buffs.melee_heavy_power_level_modifier = 0.03`** per stack up to `4` stacks (**`+12%` Heavy Melee Strength** for **`5.0s`**, `refresh_duration_on_stack = true`).
  - **True Strength Multiplier:** Because it modifies `power_level_modifier` rather than additive `melee_heavy_damage`, it boosts **Heavy Damage, Heavy Stagger/Impact, AND Heavy Cleave** simultaneously—and **multiplies** against additive damage buffs (*Driven by Faith*, *Righteous Fury*, *Punishing Strike*)! Hitting 4 enemies in a single heavy sweep maxes all 4 stacks immediately.

---

### [Node 4] Righteous Fury
- **Lua Talent / Buff ID:** `dauntless_passive_damage_on_melee_multi_hit` · **Coords:** `(1375, 1805)`
- **Connections:** **In:** *Driven by Faith*, *Blessed Swiftness*, *Effort Brings Reward* *(Middle)*, *Inviolable Onslaught* *(Middle)* ↔ **Out:** *Blessed Swiftness*, *Might of the Ecclesiarchy*, *Inviolable Onslaught* *(Middle)*, *Sanctified Punishment* *(Middle)*
- **In-Game Tooltip:**
  > *Hitting 3 or more Enemies with a Melee Attack grants +15% Damage for 4 seconds.*
- **Actual Code Effect & Hidden Mechanics:**
  - Uses `CheckProcFunctions.on_multiple_melee_hit` (`required_num_hits = 3`), granting **`stat_buffs.damage = 0.15` (+15% ALL Damage — Melee, Ranged, Explosions, AND active DoTs!)** for **`4.0s`** (`max_stacks = 1`, refreshes on multi-hit). Quick-swapping to a Meltagun or tossing a grenade right after a 3-target melee cleave inherits the `+15%` damage!

---

### [Node 5] Blessed Swiftness
- **Lua Talent / Buff ID:** `dauntless_passive_attack_speed_based_on_faith` · **Coords:** `(1575, 1805)`
- **Connections:** **In:** *Driven by Faith*, *Hammer Blows*, *Righteous Fury*, *Fleet of Foot* ↔ **Out:** *Righteous Fury*, *Fleet of Foot*, *Might of the Ecclesiarchy*, *Resolute*
- **In-Game Tooltip:**
  > *+2.5% Attack Speed for every 10 Current Faith, up to a maximum of +12.5%.*
- **Actual Code Effect & Hidden Mechanics:**
  - **🔥 CAPS AT JUST `50` FLAT FAITH + BUFFS RANGED FIRE RATE TOO!**
    1. Grants `stat_buffs.attack_speed` (**global Attack Speed — boosts BOTH Melee swing speed AND Ranged rate of fire!**).
    2. Because `max_num_stacks = 0.125 / 0.025 = 5` (`5 × 10 = 50` flat Faith!), **you hit the maximum `+12.5%` Global Attack Speed at just `50` Current Faith**!
    3. Even with a default `100` Faith pool, **you can spend `50` Faith (`50 → 100` remaining) and lose `0%` Attack Speed**—and at `150–200` Max Faith, you have a `100–150` Faith cushion above the cap!

---

### [Node 6] Fleet of Foot
- **Lua Talent / Buff ID:** `dauntless_passive_ranged_defense_while_sprinting` · **Coords:** `(1775, 1805)`
- **Connections:** **In:** *Hammer Blows*, *Blessed Swiftness* ↔ **Out:** *Blessed Swiftness*, *Resolute*, *Ardent Vengeance*
- **In-Game Tooltip:**
  > *+5% Sprint Speed. While Sprinting you have +20% Ranged Damage Reduction.*
- **Actual Code Effect & Hidden Mechanics:**
  - Permanent `+5%` Sprint Speed (`sprint_movement_speed = 0.05`).
  - While `ConditionalFunctions.is_sprinting` is true (**even when sprinting at `0` Stamina!**), grants `ranged_damage_taken_multiplier = 0.80` (**`20%` Ranged Damage Reduction to BOTH Toughness and Health**), offsetting the Novitiate's base `1.0x` sprint Toughness damage state modifier down to `0.80x`.

---

### [Node 7] Might of the Ecclesiarchy
- **Lua Talent / Buff ID:** `dauntless_passive_melee_hits_give_impact` · **Coords:** `(1475, 1985)`
- **Connections:** **In:** *Righteous Fury*, *Blessed Swiftness*, *Resolute*, *Sanctified Punishment* *(Middle)* → **Out:** *Auto-Chastise*, *Resolute*, *Miraculous Replenishment* *(Bypass Rail)*, *Sanctified Punishment* *(Middle)*
- **In-Game Tooltip:**
  > *Melee Hits increase Melee Impact by +5% and Melee Cleave by +10% for 5 seconds, stacking 5 times.*
- **Actual Code Effect & Hidden Mechanics:**
  - Stacks per enemy hit (`CheckProcFunctions.on_melee_hit`) up to `5` stacks for **`5.0s`** (`refresh_duration_on_stack = true`):
    - **`+25%` Melee Stagger Impact** (`melee_impact_modifier = 0.05 × 5`)
    - **`+50%` Melee Hit-Mass Cleave** (`max_melee_hit_mass_attack_modifier = 0.10 × 5`)
  - Essential enabler for *Righteous Fury* (3+ targets/swing) and *Penitent Eviscerator* / *Novitiate Blade* horde clear!

---

### [Node 8] Resolute
- **Lua Talent / Buff ID:** `dauntless_passive_melee_faith_scaling` · **Coords:** `(1655, 1985)`
- **Connections:** **In:** *Blessed Swiftness*, *Fleet of Foot*, *Might of the Ecclesiarchy*, *Ardent Vengeance* → **Out:** *Auto-Chastise*, *Might of the Ecclesiarchy*, *Ardent Vengeance*
- **In-Game Tooltip:**
  > *Gain up to +15% Damage based on Current Faith. Gain up to +15% Damage Resistance based on Missing Faith.*
- **Actual Code Effect & Hidden Mechanics:**
  - Scales continuously every frame with `p = remaining_faith / max_faith` (`remaining_ability_resource_percentage`):
    - **All Damage (`stat_buffs.damage` — Melee, Ranged, Explosions & DoTs!):** `+15% × p`
    - **All-Damage Resistance (`damage_taken_multiplier` — BOTH Toughness & Health!):** `15% × (1 - p)`
  - **Dynamic Equilibrium:** At `100%` Faith you have **`+15%` All Damage / `0%` DR**; at `50%` Faith you have **`+7.5%` All Damage / `7.5%` DR**; at `0%` Faith (or at the tail end of *Miraculous Resilience* / *Auto-Chastise* tanking!) you smoothly gain **`15.0%` All-Damage Resistance** right as your Faith bottoms out! *(Note: Because it uses `%` of Max Faith, expanding Max Faith to `150–200` shifts the 50% midpoint to `75–100` Faith.)*

---

### [Node 9] Ardent Vengeance
- **Lua Talent / Buff ID:** `dauntless_passive_melee_kills_increase_ability_resource_restored` · **Coords:** `(1835, 1985)`
- **Connections:** **In:** *Fleet of Foot*, *Resolute* → **Out:** *Auto-Chastise*, *Resolute*, *Conduit of His Will* *(Far-Right Bypass Rail)*
- **In-Game Tooltip:**
  > *Melee Kills grant +15% Faith Regeneration for 5s, stacking 3 times.*
- **Actual Code Effect & Hidden Mechanics:**
  - Each melee kill adds `1` stack of `combat_ability_resource_regen_modifier = +0.15` up to `3` stacks (**`+45%` Faith Regen Speed** = `+0.45` Faith/sec) for **`5.0s`** (`refresh_duration_on_stack = true`, so 1 melee kill every 5 seconds maintains all 3 stacks indefinitely!).

---

## 3. Right Keystone: *Auto-Chastise* & Its 6 Modifiers (`y = 2090 → 2345` — 7 Nodes)

### [Node 10] KEYSTONE: Auto-Chastise
- **Lua Talent / Buff ID:** `dauntless_keystone_auto_chastise` · **Coords:** `(1640, 2090)`
- **Mutual-Exclusion Lock:** `exclusive_group = "keystones"` *(Locks: **Sainted Reliquae**, **God Emperor's Beacon**)*
- **Connections:** **In:** *Might of the Ecclesiarchy*, *Resolute*, *Ardent Vengeance* → **Out:** *Pious Mantra*, *Catechism of Rivening*, *Catechism of Aversion*
- **In-Game Tooltip:**
  > *25% of Damage Taken is instead absorbed by Faith.*
  > *Melee Kills grant +1% Melee Strength and +0.5% Movement Speed, up to 12 stacks, lasting 5s. Stacks are lost one at a time.*
  > *You can no longer generate faith while wielding a ranged weapon.*
- **Actual Code Mechanics (`dauntless_keystone_auto_chastise`, `damage_taken_calculation.lua`, `player_unit_ability_extension.lua`):**
  1. **Stage-3 Health-Only Faith Absorption (`ABILITY_RESOURCE_COST_MULTIPLIER = 0.5`):**
     - Applies **strictly to damage that reaches your real Health bar** (after Stage-1 Damage Resistance, Stage-2 Toughness / Toughness spill-over, and any Gilded Health buffer!). Ordinary 100%-Toughness ranged hits cost **0 Faith**.
     - **Conversion Ratio:** Absorbs **`25%`** of incoming Health damage (`37%` with 12-stack *Catechism of Aversion*, `45%` with 20-stack *Aversion* + *Austerity*) at **`0.5` Faith per `1.0` Health absorbed** (`1` Faith = `2` HP saved; a full `100` Faith pool can absorb up to `200` HP of redirected damage!).
     - Automatically sets its multiplier to `0` while knocked down (`is_knocked_down and 0 or 1`) so enemies beating on your downed body won't drain your Faith.
     - **🔥 Hidden Bonus Proc:** If a heavy hit causes *Auto-Chastise* to consume **`≥ 10` actual Faith in one hit** (`≥ 20` HP absorbed), `consume_ability_resource` fires `on_combat_ability_resource_consumed`, **automatically triggering *Conduit of His Will* (`+10%` AS / `+5%` Move Speed), *Hardened Warrior* (`15%` Toughness regen), and *Beatific Ballistics***!
  2. **Melee Kill Ramp & Slow Single-Stack Decay (`dauntless_keystone_auto_chastise_stack`):**
     - Each melee kill grants `+1%` **Melee Strength** (`melee_power_level_modifier` — Damage + Stagger + Cleave) and `+0.5%` Movement Speed up to **`12` stacks** (`+12%` Melee Strength, `+6%` Move Speed; **`20` stacks** = `+20%` Melee Strength, `+10%` Move Speed with *Catechism of Austerity*).
     - Uses `refresh_duration_on_stack = true` AND `refresh_duration_on_remove_stack = true` (`5.0s` per stack) — meaning if you stop killing at 12 stacks, it takes **60 full seconds** (`100s` from 20 stacks!) to decay completely to 0!
  3. **Ranged Weapon Faith-Regen Lock (`wielded_slot == "slot_secondary"`):**
     - Sets `combat_ability_resource_regen_multiplier = 0` **only while your ranged weapon is actively wielded in your hands**. The instant you swap back to melee (or an Act of Faith item), full passive + buffed Faith regen resumes immediately—and **flat/instant Faith restores** (*Unkillable* `+25` Faith, *Miraculous Resilience* `100%` refill) still work even while holding your gun!

> [!CAUTION]
> **MAJOR ENGINE BUG DISCOVERED IN `damage_taken_calculation.lua` (*Auto-Chastise* vs. Faith Cost Reduction):**
> In `_calculate_ability_resource_absorbed_damage`, the server calculates:
> ```lua
> local _, actual_resource_consumed, _ = attacked_unit_ability_extension:consume_ability_resource(ability_type, target_damage_absorbtion * 0.5)
> damage_absorbed = damage_absorbed + actual_resource_consumed / 0.5
> ```
> Because `consume_ability_resource` does **not** pass `ignore_stat_buffs = true`, taking **Faith Cost Reduction**—specifically **Pious Mantra** (`-1%` per stack = `-12%` to `-20%`) and/or **Miraculous Resilience** (`-15%`)—reduces `actual_resource_consumed` and therefore **DIRECTLY REDUCES YOUR HEALTH-DAMAGE ABSORPTION % BY `-15%` TO `-32%`, EVEN AT FULL FAITH**!
> - Base `25%` absorption × *Miraculous Resilience* (`0.85`) = **`21.25%` actual HP absorbed**
> - Max `45%` absorption (*Aversion* + *Austerity*) × *Miraculous Resilience* (`0.85`) × 20-stack *Pious Mantra* (`0.80`) = **`30.6%` actual HP absorbed** (instead of `45%`!)
> You spend less Faith per hit, **but take correspondingly MORE real Health damage**! Avoid *Pious Mantra* if your goal is maximum tank absorption.

---

### Auto-Chastise Keystone Modifiers (6 Nodes — **0 Hard Mutual-Exclusion Locks!**)

| # | Modifier Name & Lua ID | Coords & Locks | In-Game Tooltip | Actual Code Math & Hidden Interactions |
| :---: | :--- | :---: | :--- | :--- |
| **11** | **Pious Mantra**<br>`dauntless_keystone_auto_chastise_abilities` | `(1565, 2225)`<br>No Lock | *Each stack reduces Faith Costs by -1%.* | Reduces Act of Faith costs (`combat/grenade_ability_resource_cost_per_use_modifier = -0.01 × stacks`) AND all `consume_ability_resource` spends (`stepped_stat_buffs`: `1 - 0.01 × stacks`, **`-12%` at 12 stacks / `-20%` at 20 stacks**).<br>• **⚠️ Double-Edged Bug:** As shown above, shrinks *Auto-Chastise*'s actual HP absorption % by `1%` per stack (`0.88x` at 12 stacks, `0.80x` at 20 stacks), and can discount `10`-Faith spends (like *My Faith is Unbreakable*) below the `10`-Faith trigger threshold of *Conduit of His Will*! Best reserved for 1- or 2-ability spam builds that don't rely on max HP absorption. |
| **12** | **Catechism of Rivening**<br>`dauntless_keystone_auto_chastise_rending` | `(1655, 2225)`<br>No Lock | *+10% Melee Rending while at or above 8 stacks.* | Attaches `dauntless_keystone_auto_chastise_rending_bonus` (`melee_rending_multiplier = +0.10`) whenever `stacks >= 8`, removing it only if stacks decay to `7`. Because stacks decay 1 every `5s`, hitting `12` stacks gives you **`25` seconds** (`65s` from `20` stacks!) of guaranteed `+10%` Melee Rending even without a single kill! |
| **13** | **Catechism of Aversion**<br>`dauntless_keystone_auto_chastise_damage_taken_faith` | `(1745, 2225)`<br>No Lock | *Each stack increases the Damage Taken absorbed by Faith, by 1%.* | Adds `+1%` per stack to `damage_taken_percentage_absorbed_by_combat_ability_resource`:<br>• At `12` stacks: `25% + 12%` = **`37%` Health Damage absorbed by Faith**<br>• At `20` stacks (*with Austerity*): `25% + 20%` = **`45%` Health Damage absorbed by Faith** (at `0.5` Faith per `1` HP absorbed). |
| **14** | **Catechism of Devotion**<br>`dauntless_keystone_auto_chastise_faith_gen` | `(1565, 2345)`<br>No Lock | *+1.5% Faith Regeneration per stack.* | Adds `+1.5%` `combat_ability_resource_regen_modifier` per stack (**`+18%` Faith Regen at 12 stacks**, **`+30%` Faith Regen at 20 stacks**; additive with *Ardent Vengeance* `+45%` and *Path of the Penitent* `+25–75%`!). |
| **15** | **Catechism of Repulsion**<br>`dauntless_keystone_auto_chastise_toughness` | `(1655, 2345)`<br>No Lock | *5% Toughness replenished on Melee and Ranged kills while at or above 8 stacks.* | Whenever `stacks >= 8` (including the **8th melee kill itself**, since stack addition runs on line 907 *before* the `>= 8` check on line 913!), **every Melee kill restores `+5%` bonus Toughness** (`10%` total with base `5%` melee-kill recovery; `15%` on melee weakspot kill with *Punishing Shot*!) AND **every Ranged kill restores `5%` instant Toughness**! |
| **16** | **Catechism of Austerity**<br>`dauntless_keystone_auto_chastise_no_abilities` | `(1745, 2345)`<br>No Lock | *Increase Max Stacks to 20 when no more than one Act of Faith is selected.* | Checks `not has_combat_ability_equipped or not has_grenade_ability_equipped` on spawn. Equipping **either `1` Act of Faith OR `0` Acts of Faith** raises the stack cap from **`12 → 20` stacks** (`+20%` Melee Strength, `+10%` Move Speed, `+30%` Faith Regen with *Devotion*, `45%` HP absorption with *Aversion*, plus an intense screenspace aura at `≥ 15` stacks!). *(Note: Equipping 1 top-tier Act like **Shield of Aversion** or **Neural Whip** gives full 20-stack Austerity value while saving 1–4 upper-tree points!)* |

---

## 4. Deep-Right Passives (`y = 2465 → 2945` — 10 Nodes)

### [Node 17] Miraculous Replenishment
- **Lua Talent / Buff ID:** `dauntless_passive_melee_kills_reload_ammo` · **Coords:** `(1475, 2465)` *(Inner-Right Bypass Rail)*
- **Connections:** **In:** *Might of the Ecclesiarchy*, *Unshakeable Belief* ↔ **Out:** *Unshakeable Belief*, *Bloodlust*, *Miraculous Resilience*
- **In-Game Tooltip:**
  > *Melee Kills reload 10% of your clip from your reserve, rounded up.*
- **Actual Code Effect & Hidden Mechanics:**
  - Executes `amount = clamp(ceil(max_ammo_in_clip * 0.10), 0, missing_ammo_in_clip)` → `Ammo.transfer_from_reserve_to_clip` + `ReloadStates.reset`!
  - **🔥 `math.ceil` Breakpoint Magic for Low-Capacity Weapons:**
    - Any weapon with `1–10` clip size (**Meltagun**, **Shotguns**, **Revolver**, **Condemnor Stakethrower**): `1` melee kill = **`1` round loaded directly into your magazine** (`10` kills = full `10`-round mag, **zero reload animation ever**!).
    - `11–20` clip size (**Bolter** [`15` rounds]): `1` melee kill = **`2` bolts loaded per kill** (`8` melee kills refills an entire `15`-round Bolter magazine while your gun stays holstered, avoiding *Auto-Chastise*'s ranged-wield Faith lock!).
    - Also calls `ReloadStates.reset`, so if you cancelled a staged reload halfway through, auto-reloading cleanly resets the chambered state!

---

### [Node 18] Unshakeable Belief
- **Lua Talent / Buff ID:** `dauntless_passive_stun_immunity` · **Coords:** `(1655, 2465)`
- **Connections:** **In:** *Catechism of Devotion*, *Catechism of Repulsion*, *Catechism of Austerity*, *Miraculous Replenishment*, *Conduit of His Will*, *Bloodlust* → **Out:** *Miraculous Replenishment*, *Conduit of His Will*, *Bloodlust*, *Unburdened*
- **In-Game Tooltip:**
  > *You are Immune to Stuns and have 10% Toughness Damage Reduction.*
- **Actual Code Effect & Hidden Mechanics:**
  - Permanently grants **`keywords.stun_immune`** (complete immunity to melee hitstun, Rager combos, Gunner stagger-locks, Toughness-break stagger, and non-disable shockwaves—essential for uninterrupted melee revving and manual revives!) plus permanent **`10%` TDR** (`0.90x` multiplicative).

---

### [Node 19] Conduit of His Will
- **Lua Talent / Buff ID:** `dauntless_passive_aoe_push_and_attack_speed_on_resource_consumption` · **Coords:** `(1835, 2465)` *(Far-Right Bypass Rail)*
- **Connections:** **In:** *Ardent Vengeance*, *Unshakeable Belief* ↔ **Out:** *Unshakeable Belief*, *Unburdened*, *Press the Advantage*
- **In-Game Tooltip:**
  > *When spending 10 or more Faith at one time, gain +10% Attack Speed and +5% Movement Speed for 6s.*
- **Actual Code Effect & Hidden Mechanics:**
  - *(Code Trivia: Despite its internal script name `aoe_push_and_attack_speed...`, the beta AoE push was removed; live code grants strictly `+10%` Global Attack Speed + `+5%` Movement Speed for `6.0s`.)*
  - Procs on `actual_resource_consumed >= 10`: triggers on **any Act of Faith**, **any Faith Weapon Special** (Stakethrower `15`, Blade/Shield `20`), **Double-Tag (`25`)**, **Unblockable Blocks (`10`, provided you don't run Faith Cost Reduction!)**, AND **any single Health hit where *Auto-Chastise* absorbs `≥ 20` HP (`≥ 10` Faith)**!

---

### [Node 20] Bloodlust
- **Lua Talent / Buff ID:** `dauntless_passive_stamina_on_melee_kill` · **Coords:** `(1565, 2585)`
- **Connections:** **In:** *Miraculous Replenishment*, *Unshakeable Belief*, *Unburdened* ↔ **Out:** *Unshakeable Belief*, *Unburdened*, *Path of the Penitent*, *Punishing Strike*
- **In-Game Tooltip:**
  > *Melee kills restore 7.5% Stamina. Can only occur once per attack.*
- **Actual Code Effect & Hidden Mechanics:**
  - Resets `triggered = false` on `on_sweep_start`, restoring **`7.5%` Max Stamina** on the 1st kill of each melee swing (`Stamina.add_stamina_percent`). Fuels infinite push-attack loops (and indirectly feeds *Effort Brings Reward*'s `10%` Toughness per `1` Stamina spent!).

---

### [Node 21] Unburdened
- **Lua Talent / Buff ID:** `dauntless_passive_dodge_toughness` · **Coords:** `(1745, 2585)`
- **Connections:** **In:** *Unshakeable Belief*, *Conduit of His Will*, *Bloodlust* ↔ **Out:** *Bloodlust*, *Path of the Penitent*, *Purifying Flame*
- **In-Game Tooltip:**
  > *Gain +1 Effective Dodge. Successful dodges replenish 10% Toughness over 3s.*
- **Actual Code Effect & Hidden Mechanics:**
  - Permanently adds `extra_consecutive_dodges = +1` (crucial for heavy low-dodge weapons like *Penitent Eviscerator*, *Bolter*, *Meltagun*, and *Blade & Shield*).
  - Every successful dodge (evading an incoming melee swing or ranged attack lock, or dashing with *Chirurgeon's Tools + Swift Response* `is_dodging = true`) restores **`10%` Max Toughness over `3.0s`** (`3.33%/s`, `allow_proc_while_active = true` refreshes pool on repeat dodges).

---

### [Node 22] Path of the Penitent
- **Lua Talent / Buff ID:** `dauntless_keystone_increased_ability_resource_regen_health_scaling` · **Coords:** `(1655, 2705)`
- **Connections:** **In:** *Bloodlust*, *Unburdened* → **Out:** *Punishing Strike*, *Purifying Flame*
- **In-Game Tooltip:**
  > *Gain between +25% and +75% Faith Regeneration Speed, based on Missing Health.*
- **Actual Code Effect & Hidden Mechanics:**
  - **🔥 ALWAYS GRANTS `+25%` FAITH REGEN EVEN AT 100% FULL HEALTH!**
    Formula (`lines 1639–1644`):
    $$\text{Regen Bonus} = 0.25 + \frac{\lfloor 50 \times (1 - \text{current\_health\_percent}) \rfloor}{100}$$
    - At **`100%` HP (`200/200`):** **`+25%` Faith Regen** (`1.25` Faith/s baseline — best unconditional 1-point passive Faith regen node in the entire tree!)
    - At **`50%` HP (`100/200`):** **`+50%` Faith Regen**
    - At **`1 HP` (e.g., during *Miraculous Resilience* or *Shield of Aversion*!):** **`+74%–75%` Faith Regen**!
    - **Counts Corrupted / Grimoire Health:** `current_health_percent()` measures remaining green Health against total uncorrupted Max Health, so **permanent Corruption and Grimoires permanently boost your Faith Regeneration Speed**!

---

### [Node 23] Punishing Strike
- **Lua Talent / Buff ID:** `dauntless_passive_increased_melee_damage_on_first_target` · **Coords:** `(1565, 2825)`
- **Connections:** **In:** *Bloodlust*, *Path of the Penitent*, *Purifying Flame* ↔ **Out:** *Purifying Flame*, *Miraculous Resilience*
- **In-Game Tooltip:**
  > *+10% Melee Damage against first Enemy hit with each attack. Heavy Melee Attacks instead deal +20%.*
- **Actual Code Effect & Hidden Mechanics:**
  - Grants `first_target_melee_damage_modifier = +0.10` AND `first_target_heavy_melee_damage_modifier = +0.10` (`+10% + 10% = +20%` additive on Heavy Attacks' primary target `target_number == 1`; `+10%` on Light/Push-Attack primary target). Premier elite/boss execution node for *Penitent Eviscerator* revved heavies and *Novitiate Blade* overhead/stab heavies.

---

### [Node 24] Purifying Flame
- **Lua Talent / Buff ID:** `dauntless_passive_burn_on_melee_hit` · **Coords:** `(1745, 2825)`
- **Connections:** **In:** *Unburdened*, *Path of the Penitent*, *Punishing Strike* ↔ **Out:** *Punishing Strike*, *Press the Advantage*
- **In-Game Tooltip:**
  > *Melee hits apply 1 stacks of Burn, up to 12 stacks.*
- **Actual Code Effect & Hidden Mechanics:**
  - Every non-killing damaging melee hit (`on_melee_hit + on_non_kill + on_damaging_hit`, `100%` proc chance) applies `1` stack of standard Burn (`"flamer_assault"`) to **every cleaved enemy hit**, up to `12` stacks (refreshing duration at `12` stacks).
  - Satisfies **both** `keywords.burning` AND hardcoded `"flamer_assault"` checks (*Sanctified Restoration*, *Sanctified Protection*, *Divine Weapon*, *Revitalising Aura*)!
  - **⚠️ CONFIRMED LUA CODE BUG (`dauntless_buff_templates.lua` line 1746):**
    ```lua
    local player_unit = template_context.player -- BUG: `Player` table instead of `template_context.unit`!
    hit_unit_buff_extension:add_internally_controlled_buff_with_stacks("flamer_assault", stacks_to_add, t, "owner_unit", player_unit)
    ```
    Because the developer wrote `template_context.player` (a `Player` object table) instead of `template_context.unit` (the player's `Unit`), if *Purifying Flame* is the first source to ignite an enemy:
    1. Its Burn DoT ticks pass a non-Unit `attacking_unit` to `Attack.execute`, so **the Burn ticks do NOT inherit your personal Strength / Rending / `+Damage vs Burning` stat buffs**!
    2. If an enemy dies *strictly* to *Purifying Flame*'s Burn tick (rather than your weapon blow), **`on_kill` talents (like *Revitalising Aura*) and scoreboard damage attribution will not credit you**! *(Direct melee/ranged killing blows against that Burning enemy still proc *Revitalising Aura* normally.)*

---

### [Node 25] Miraculous Resilience
- **Lua Talent / Buff ID:** `dauntless_passive_resist_death` · **Coords:** `(1475, 2945)`
- **Connections:** **In:** *Miraculous Replenishment*, *Punishing Strike*, *Press the Advantage* ↔ **Out:** *Press the Advantage*
- **In-Game Tooltip:**
  > *-15% Faith Cost. Taking Lethal Damage doesn't knock you down. Instead, replenish 100% Faith and drain 10 Faith per second. Reaching 0% Faith knocks you down.*
- **Actual Code Effect & Hidden Mechanics (`dauntless_passive_resist_death` & `_effect`):**
  1. **Always-On `-15%` Global Faith Cost (`multiplier = 0.85`):**
     - Multiplies **all** Act of Faith costs (`Icon of Purity: 100 → 85`, `Chirurgeon's Tools: 75 → 63.75`, `Shield of Aversion: 65 → 55.25`, `Auto-Broadcaster: 50 → 42.5`, `Grenade: 35 → 29.75`, `Neural Whip: 20 → 17`) AND Weapon Special / Double-Tag / Passive Faith costs!
     - **⚠️ Two Threshold Side-Effects to Know:**
       - Reduces *Auto-Chastise*'s Health-damage absorption % by `0.85x` (`25% → 21.25%`, or `45% → 38.25%`) due to the `damage_taken_calculation.lua` bug documented above.
       - Discounts `10`-Faith *My Faith is Unbreakable* blocks to `8.5` Faith (`< 10`, skipping *Conduit of His Will* / *Hardened Warrior*) and discounts `15`-Faith Stakethrower *Bless* to `12.75` Faith (`< 15`, skipping *God Emperor's Beacon* Radiate!).
  2. **Borrowed-Time Death Prevention (`keywords.resist_death` → `dauntless_passive_resist_death_effect`):**
     - **ZERO COOLDOWN!** Triggers whenever a hit `would_die` while you are not already `unkillable` (so if *Shield of Aversion* or *Unkillable* is currently active, it smartly **holds** *Miraculous Resilience* in reserve instead of wasting it!).
     - Instantly refills your Faith bar to **`100%` of Max Faith** (`100`, `150`, or `200` Faith!), grants **`keywords.unkillable`**, and applies a flat **`-10.0` Faith/sec drain** (`combat_ability_resource_flat_cost_per_second = 10`).
     - **⚠️ There Is NO Time Limit—Reaching `0` Faith ALWAYS Downs (or Kills!) You:**
       - Look at `conditional_exit_func` (lines 1903–1924): the **only** built-in exit condition is `remaining_ability_resource <= 0`, which immediately calls `PlayerDeath.knock_down` (or **`PlayerDeath.die` if you are on your final remaining Wound `current_wounds <= 1`!**). Even healing green HP via *Stirring Rhetoric* or a Medipack does **not** remove the `-10/s` drain buff (only full state reset via Medicae / knockdown-revive clears it, after which it is **immediately ready again with `0s` cooldown** on your next wound!).
       - **How Long You Can Fight Unkillable:**
         - Default `100` Faith with `1.0/s` base regen (`-9.0/s` net): **`11.1` seconds**
         - With *Path of the Penitent* (`+75%` at 1 HP) + *Ardent Vengeance* (`+45%`) + *Devotion* (`+30%`) (`2.5/s` regen → `-7.5/s` net): **`13.3` seconds** at `100` Max Faith, or **`26.7` seconds** at `200` Max Faith!
         - **Watch Out With *Auto-Chastise*:** Taking unblocked hits while at `1 HP` still triggers *Auto-Chastise*'s Faith absorption (draining extra Faith!), and wielding your ranged weapon turns off Faith regen (`-10.0/s` full drain). Block/dodge and stay on melee to maximize your Borrowed Time window to secure a clutch team wipe rescue or reach a Medicae Station!

---

### [Node 26] Press the Advantage
- **Lua Talent / Buff ID:** `dauntless_passive_rending_on_weakspot_hit` · **Coords:** `(1835, 2945)`
- **Connections:** **In:** *Conduit of His Will*, *Purifying Flame*, *Miraculous Resilience* ↔ **Out:** *Miraculous Resilience*
- **In-Game Tooltip:**
  > *+4% Melee Rending for 4s on Melee Weakspot Hit, stacking 3 times.*
- **Actual Code Effect & Hidden Mechanics:**
  - `CheckProcFunctions.on_weakspot_hit_melee` adds `1` stack of `melee_rending_multiplier = +0.04` up to `3` stacks (**`+12%` Melee Rending**) for **`4.0s`** (`refresh_duration_on_stack = true`; cleaving 3 heads in a single horizontal swing instantly caps all `3` stacks!).
  - Stacks additively with *Catechism of Rivening* (`+10%`) for **`+22%` permanent personal Melee Rending** against Carapace (Crushers/Scab Captains) and Flak/Unyielding armor!

---

## 5. Summary Cheat-Sheet: Right-Branch Standouts & Critical Bug Warnings

| Talent | Verdict / Tier | Must-Know Code Truth |
| :--- | :---: | :--- |
| **Blessed Swiftness** | **S+ Universal** | **`+12.5%` Global Attack Speed (Melee + Ranged)** that caps at just **`50` flat Faith**! |
| **Restored by Violence** | **S+ Hybrid Sustain** | Secretly works on **Ranged Hits** too (`4% + 3% + 2% + 1%` = up to **`10%` Toughness per swing OR shot**, 0 kills needed!). |
| **Path of the Penitent** | **S-Tier Faith Engine** | Always grants **`+25%` Faith Regen even at full HP**, scaling up to **`+75%`** with missing/corrupted/Grimoire HP. |
| **Unshakeable Belief** | **S-Tier Melee Anchor** | Permanent **Stun Immunity** + **`10%` TDR** for 1 point (reachable via bypass rails on any Keystone!). |
| **Miraculous Replenishment** | **S-Tier Melta/Bolter** | `ceil(10% clip)` per melee kill = **`1` Meltagun/Shotgun shell or `2` Bolter rounds loaded per melee kill** (zero manual reloads!). |
| **Auto-Chastise + Austerity** | **A+ Melee Juggernaut** | Running `1` Act of Faith still unlocks **`20` stacks** (`+20%` Melee Strength, `+10%` Move Speed, up to `45%` HP→Faith absorption). **Avoid *Pious Mantra* if maximizing HP absorption** due to the `consume_ability_resource` bug! |
| **Miraculous Resilience** | **A-Tier Clutch (Know Rules!)** | `-15%` global Faith Cost + `0s`-cooldown **`11s–27s+` Unkillable Borrowed Time** on lethal hit—*but* guarantees knockdown (or death on last wound) once Faith hits `0`, and shrinks `10`/`15`-Faith spend triggers! |
| **Purifying Flame** | **B-Tier (Owner Bug)** | Applies `1–12` `"flamer_assault"` stacks on melee hit (activating burn talents), *but* `owner_unit = template_context.player` bug prevents DoT ticks from scaling with your buffs or crediting DoT-only `on_kill` procs. |
