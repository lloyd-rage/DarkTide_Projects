# Phase 4: Middle Branch Deep Dive — Tanking, Blocking, DR Math & *God Emperor's Beacon* (25 Nodes)

> **Source Ground Truth:** Extracted from Patch `1.14.1` Lua scripts (`dauntless_tree.lua` v9, `dauntless_talents.lua`, `talent_settings_dauntless.lua`, `dauntless_buff_templates.lua`, `dauntless_double_tag_settings.lua`, and `dauntless_double_tag_templates.lua`), cross-referenced against Patch `1.14.1` damage-pipeline math and community Havoc 40 testing.

---

## 1. Branch Architecture & The 4-Stage Novitiate Damage Pipeline

### How You Enter & Route Through the Middle Branch (`835 ≤ x ≤ 1365`)
Unlike the Left and Right branches, **the Central Root does NOT connect directly downward into the Middle column**. You enter the Middle Branch at `y = 1625` via either:
- **From Left Entry (*Strength in Congregation*):** → **Inspiring Aura** `(935, 1625)`
- **From Right Entry (*Restored by Violence*):** → **Effort Brings Reward** `(1295, 1625)` *(or cross lower at `y = 1805 / 1985` via **Shared Boon**, **Lethal Proximity**, **Inviolable Onslaught**, or **Sanctified Punishment**)*

Just like the Left Branch, **outer flanking bypass rails** allow non-Beacon builds to skip *God Emperor's Beacon* `(1100, 2090)` and still grab top-tier defensive anchors like **My Faith is Unbreakable**, **Blessed Constitution**, and **Shield of Faith**:
- **Mid-Left Bypass Rail:** *Lethal Proximity* `(935, 1985)` → *Expert Duellist* `(935, 2465)`
- **Mid-Right Bypass Rail:** *Sanctified Punishment* `(1295, 1985)` → *Sanctified Retribution* `(1295, 2465)`

---

### The 4-Stage Sisters Novitiate Damage Reduction Pipeline

Because the Middle Branch concentrates the highest density of defensive stats in Darktide, understanding the exact engine execution order is critical:

```mermaid
flowchart LR
    HIT["Incoming Enemy Hit"] --> S1["Stage 1: Damage Resistance<br/>(damage_taken_multiplier)<br/>Reduces BOTH Toughness & Health"]
    S1 --> S2["Stage 2: Toughness DR<br/>(toughness_damage_taken_multiplier)<br/>Reduces Toughness Damage Only"]
    S2 --> S3["Stage 3: Faith Absorption<br/>(Auto-Chastise Keystone)<br/>Diverts 25%–45% of HP Damage to Faith"]
    S3 --> S4["Stage 4: Per-Hit Health Cap<br/>(My Faith is Unbreakable)<br/>Clamps Final HP Damage to ≤ 75"]
```

- **Intra-Talent Stacks Are Additive:** Stacks within a *single* talent add linearly before multiplying (e.g., `25` stacks of *Radiance* = `1 - 0.01 × 25 = 0.75x` [`25%` DR]; `10` stacks of *Shield of Faith* = `1 - 0.02 × 10 = 0.80x` [`20%` DR]; `4` Wounds of *Blessed Constitution* = `1 - 0.025 × 4 = 0.90x` [`10%` DR]).
- **Separate Talents Are Multiplicative:** Different sources multiply together via $\text{Total DR} = 1 - \prod (1 - \text{DR}_i)$:
  - *Example (Passive Standing DR on Damnation):* *Shield of Faith* (`20%`) + *Blessed Constitution* (`10%` at 4 Wounds) + *Radiance* (`25%` at 25 stacks) + *Protective Mantra* (`10%`) = $1 - (0.80 \times 0.90 \times 0.75 \times 0.90) = \mathbf{51.4\%}$ **All-Damage Resistance** *(before Toughness DR or Shield of Aversion's `75%` DR are even applied!)*.
  - *(Exception: **Accusing Oratory** uses `damage_taken_vs_taunted = -0.25`, an `additive_multiplier` against enemy outgoing damage bonuses rather than `damage_taken_multiplier`.)*

---

## 2. Upper-Middle Passives (`y = 1625 → 1985` — 8 Nodes)

### [Node 1] Inspiring Aura
- **Lua Talent / Buff ID:** `dauntless_passive_allies_get_toughness_replenishment_and_corruption_resistance` · **Coords:** `(935, 1625)`
- **Connections:** **In:** *Strength in Congregation* *(Left)* → **Out:** *Shared Boon*, *Beacon of Virtue*
- **In-Game Tooltip:**
  > *You and allies in Coherency gain +20% Toughness Replenishment and +20% Corruption Resistance. The Toughness Replenishment benefit does not stack.*
- **Actual Code Effect & Hidden Mechanics:**
  - Applies Coherency `stepped_stat_buff` (`max_stacks = 4`):
    - **`+20%` Toughness Replenishment (`toughness_replenish_modifier = 0.20`):** Boosts Coherency Toughness regen, melee-kill Toughness recovery, and talent/blessing Toughness restores. Locked at `+20%` regardless of how many Novitiates run this node.
    - **`+20%` Corruption Resistance (`corruption_taken_multiplier = 1 - 0.20 * stacks`):** **STACKS ADDITIVELY ACROSS MULTIPLE NOVITIATES!** If 2, 3, or 4 Sisters Novitiate in Coherency all take *Inspiring Aura*, team Corruption Resistance reaches **`40% / 60% / 80%`**!

---

### [Node 2] Effort Brings Reward
- **Lua Talent / Buff ID:** `dauntless_passive_spent_stamina_replenish_toughness` · **Coords:** `(1295, 1625)`
- **Connections:** **In:** *Restored by Violence* *(Right)* → **Out:** *Inviolable Onslaught*, *Righteous Fury* *(Right)*
- **In-Game Tooltip:**
  > *Spending 1 Stamina replenishes 10% Toughness over 3s.*
- **Actual Code Effect & Hidden Mechanics:**
  - Tracks frame-by-frame Stamina drops (`dif = last_stamina - current_stamina`) in an accumulator (`spent_stamina`).
  - **Fractional Stamina Accumulates Cleanly:** You do **not** need to spend `1.0` full bar of Stamina in a single action! Every small block, push, sprint tick, or push-attack adds to `spent_stamina`; each time the running sum crosses `1.0`, it subtracts `1.0` and triggers/refreshes `10%` Max Toughness over `3.0s` (`3.33%/s`, `max_stacks = 1`, `refresh_duration_on_stack = true`).
  - Works seamlessly during **sprinting, blocking, pushing, and weapon-special stamina drains** (and ignores max-stamina swaps when switching weapons so swapping weapons doesn't falsely count as spent stamina!).

---

### [Node 3] Shared Boon
- **Lua Talent / Buff ID:** `dauntless_passive_toughness_sharing` · **Coords:** `(855, 1805)`
- **Connections:** **In:** *Inspiring Aura*, *Beacon of Virtue*, *Emboldened by Persecution* *(Left)*, *Sanctioned Slaughter* *(Left)* ↔ **Out:** *Beacon of Virtue*, *Lethal Proximity*, *Sanctioned Slaughter* *(Left)*, *Sanctified Restoration* *(Left)*
- **In-Game Tooltip:**
  > *+15% Toughness Replenishment. Allies in Coherency Replenish 25% of any Toughness that you Replenish.*
- **Actual Code Effect & Hidden Mechanics:**
  - Permanently grants yourself `+15%` `toughness_replenish_modifier` (stacks additively with *Inspiring Aura* for `+35%` self Toughness replenishment!).
  - Listens to `proc_events.on_toughness_replenished`: whenever you regain Toughness from **any source** (melee kills, Coherency regen, *Strength in Congregation*, *Effort Brings Reward*, *Expert Duellist* blocks, *Icon of Purity*, *Neural Whip*, weapon blessings, etc.), every ally in Coherency receives **`25%` of your restored Toughness as flat Toughness** (`Toughness.replenish_flat`).
  - **Anti-Infinite-Loop Guard & Overflow Note:** Uses `TOUGHNESS_SHARING_REASON` so two Novitiates running *Shared Boon* won't recursively ping-pong each other's shared ticks. Note that `params.amount` fires whenever Toughness is replenished; verify in-play whether full-bar overheal ticks count, as `Toughness.replenish` typically reports actual or attempted replenishment depending on source.

---

### [Node 4] Beacon of Virtue
- **Lua Talent / Buff ID:** `dauntless_passive_coherency_radius_increase` · **Coords:** `(1055, 1805)`
- **Connections:** **In:** *Inspiring Aura*, *Shared Boon* ↔ **Out:** *Shared Boon*, *Lethal Proximity*, *Hardened Warrior*
- **In-Game Tooltip:**
  > *Gain +20% Revive Speed and +50% Coherency radius.*
- **Actual Code Effect & Hidden Mechanics:**
  - Expands your personal Coherency tether radius from **`8.0m → 12.0m`** (`+125%` total circle area!), dramatically increasing team uptime for *Stirring Rhetoric*'s 20% damage HoT, *Strength in Congregation*, *Inspiring Aura*, *Shared Boon*, *Sainted Reliquae*, *Revitalising Aura*, and *Unkillable*!
  - Grants **`+20%` Revive / Assist Speed** (`revive_speed_modifier = 0.20`, additive with Curio Revive Speed perks; applies to knockdown revives, net removals, and ledge pull-ups).

---

### [Node 5] Inviolable Onslaught
- **Lua Talent / Buff ID:** `dauntless_passive_windup_is_uninterruptible` · **Coords:** `(1175, 1805)`
- **Connections:** **In:** *Effort Brings Reward*, *Righteous Fury* *(Right)* ↔ **Out:** *Hardened Warrior*, *Sanctified Punishment*, *Righteous Fury* *(Right)*
- **In-Game Tooltip:**
  > *Uninterruptible while charging Heavy Attacks. -100% Heavy Melee Attack Movement Speed Penalties.*
- **Actual Code Effect & Hidden Mechanics:**
  - **Zero Windup Slow:** Sets `windup_action_movespeed_reduction_multiplier = 0`, completely eliminating movement slowdowns while charging heavy melee swings (e.g., *Penitent Eviscerator*, *Mace of the Righteous*, *Novitiate Blade & Shield*).
  - **🔥 Bonus Hidden Stun Immunity:** While `Action.is_current_action_windup` is true, `conditional_keywords` grants **BOTH `keywords.uninterruptible` AND `keywords.stun_immune`**—meaning rager flurries, gunner fire, and melee hits cannot flinch or stun you out of heavy charge-ups!

---

### [Node 6] Lethal Proximity
- **Lua Talent / Buff ID:** `dauntless_passive_damage_vs_close_targets` · **Coords:** `(935, 1985)`
- **Connections:** **In:** *Shared Boon*, *Beacon of Virtue*, *Hardened Warrior*, *Sanctified Restoration* *(Left)* → **Out:** *God Emperor's Beacon*, *Hardened Warrior*, *Expert Duellist* *(Bypass Rail)*, *Sanctified Restoration* *(Left)*
- **In-Game Tooltip:**
  > *+15% Ranged Damage and +10% Melee Damage against targets in Close Range (12.5m).*
- **Actual Code Effect & Hidden Mechanics:**
  - Permanently grants `close_range_ranged_damage_modifier = 0.15` and `close_range_melee_damage_modifier = 0.10` against all enemies within **`12.5m`**.
  - Because virtually **100% of melee hits** occur well inside `12.5m`, this is unconditionally **permanent `+10%` Melee Damage** plus **`+15%` Close-Range Ranged Damage** (ideal for Meltagun, Hand Flamer, Shotguns, and aggressive melee/hybrid builds)!

---

### [Node 7] Hardened Warrior
- **Lua Talent / Buff ID:** `dauntless_passive_toughness_boost` *(buff: `dauntless_passive_toughness_and_tdr`)* · **Coords:** `(1115, 1985)`
- **Connections:** **In:** *Beacon of Virtue*, *Inviolable Onslaught*, *Lethal Proximity*, *Sanctified Punishment* → **Out:** *God Emperor's Beacon*, *Lethal Proximity*, *Sanctified Punishment*
- **In-Game Tooltip:**
  > *Gain Toughness Damage Reduction of +7.5% to +15% based on Faith. Spending 10 or more Faith at one time replenishes 15% Toughness over 5s.*
- **Actual Code Effect & Hidden Mechanics:**
  - **Continuous Faith-Ratio Scaling:** Scales linearly with `remaining_faith / max_faith` (`lerp_t` from `0.0 → 1.0`):
    - At `0%` Faith: **`7.5%` TDR** (`multiplier = 0.925`)
    - At `50%` Faith: **`11.25%` TDR** (`multiplier = 0.8875`)
    - At `100%` Faith: **`15.0%` TDR** (`multiplier = 0.85`)
    *(Note: Unlike **Shield of Faith**, which scales per `10` flat Faith up to `100`, **Hardened Warrior** uses `remaining / max`, so at `200` Max Faith you need `200` Faith for the full `15%`, though you never drop below `7.5%`!)*
  - **15% Toughness Regen on `≥ 10` Faith Spent:** Procs on **every Act of Faith, every Faith-spending Weapon Special (Stakethrower [15], Blade/Shield [20]), Double-Tag [25], AND *My Faith is Unbreakable* Unblockable Blocks [10]** (`3.0%/s` for `5.0s`, refreshes on re-proc)!

---

### [Node 8] Sanctified Punishment
- **Lua Talent / Buff ID:** `dauntless_passive_sanctification_melee_hits` · **Coords:** `(1295, 1985)`
- **Connections:** **In:** *Inviolable Onslaught*, *Hardened Warrior*, *Righteous Fury* *(Right)*, *Might of the Ecclesiarchy* *(Right)* → **Out:** *God Emperor's Beacon*, *Hardened Warrior*, *Sanctified Retribution* *(Bypass Rail)*, *Might of the Ecclesiarchy* *(Right)*
- **In-Game Tooltip:**
  > *Your Melee Attacks Smite enemies with 1 Stacks of Sanctification, increased to 2 Stacks to the first enemy hit.*
- **Actual Code Effect & Hidden Mechanics:**
  - Requires `on_melee_hit AND on_damaging_hit` against a minion (`params.damage > 0`—0-damage hits onto unpierced Carapace or Bulwark shields will **not** apply Sanctification until you deal at least `> 0` damage, e.g. via heavy attacks, crits, or Rending!).
  - Applies **`2` stacks (`2s`)** of Sanctification (`holy`) to `target_number == 1` and **`1` stack (`1s`)** to every additional cleaved enemy (`target_number >= 2`).
  - **Effortless 100% Sanctification Activator:** Instantly turns every melee weapon into a permanent activator for *Sanctified Protection* (`15%` TDR), *Sanctified Restoration* (`7.5%/s` Toughness), *Divine Weapon* (`+10%` to `+22.5%` Damage), and *Revitalising Aura*!

---

## 3. Middle Keystone: *God Emperor's Beacon* & Its 6 Modifiers (`y = 2090 → 2345` — 7 Nodes)

### [Node 9] KEYSTONE: God Emperor's Beacon
- **Lua Talent / Buff ID:** `dauntless_keystone_radiance` · **Coords:** `(1100, 2090)`
- **Mutual-Exclusion Lock:** `exclusive_group = "keystones"` *(Locks: **Sainted Reliquae**, **Auto-Chastise**)*
- **Connections:** **In:** *Lethal Proximity*, *Hardened Warrior*, *Sanctified Punishment* → **Out:** *Pious Scorn*, *Burning Light*
- **In-Game Tooltip:**
  > *Performing Staggering Attacks or blocking an attack grants 1 stacks of Radiance. Radiance grants 1% Damage Resistance and 1.5% Faith Regeneration Speed for 8s, stacking up to 25 times.*
  > *At maximum stacks, spending 15 or more Faith consumes 25 stacks and causes you to Radiate, pushing nearby enemies and granting you 50% Impact and 50% Cleave for 8s.*
- **Actual Code Mechanics (`dauntless_keystone_radiance`):**
  1. **🔥 Ranged Staggers, Pushes, AND Multi-Hit Sweeps All Build Stacks!**
     Look at `specific_check_proc_funcs[proc_events.on_hit]` (lines 1065–1071):
     ```lua
     return on_staggering_hit and (on_melee_hit or on_ranged_hit or on_push_hit)
     ```
     - **Not limited to melee!** **Ranged staggering shots** (Meltagun, Shotguns, Bolter, Hand Flamer puffs, Stakethrower), **Melee Pushes** (`on_push_hit`), **Melee Staggering Swings**, and **Blocks** (`on_block`—including blocking ranged gunfire with *Novitiate Blade & Shield*!) **all generate Radiance stacks**!
     - Even better: `on_hit` fires **per enemy staggered**, meaning a single wide shield sweep, push, or shotgun blast into a horde can generate **5–15+ stacks instantly**!
  2. **Linear All-Damage Resistance & Stack Expiry:**
     - Each stack adds `+1%` linear All-Damage Resistance (`stepped_stat_buffs`: **`25%` DR to BOTH Toughness and Health at `25` stacks**, `multiplier = 0.75`) and `+1.5%` Faith Regen Speed (**`+37.5%` Faith Regen at `25` stacks**).
     - Every staggering hit or block refreshes the **`8.0s`** timer (`allow_proc_while_active = true`), even while sitting at `25` stacks. If `8.0s` pass with zero staggers or blocks, all stacks drop at once.
  3. **Radiate Trigger (`25` Stacks + `≥ 15` Faith Consumed) & Secret Ranged Cleave:**
     - **What Triggers Radiate (`actual_resource_consumed >= 15`):** Any Act of Faith (`20–100`), **Stakethrower *Bless* (`15`)**, **Novitiate Blade *Blessed Blade* (`20`)**, **Blade & Shield *Blessed Shield* (`20`)**, or **Accusing Oratory Double-Tag (`25`)**!
     - **What Safely Preserves Stacks (`< 15` Faith):** *My Faith is Unbreakable* (`10` Faith overhead block) and *Uncorruptable* (`5` Faith cleanse) **do NOT consume your 25 stacks**!
     - **Radiate Blast & Buff (`8.0s`):** Emits an **`8.0m` 360° stagger wave** (`dauntless_keystone_radiance_aoe_push_explosion`, `ignore_stagger_reduction = true`, `2x` Carapace/Maniac, `3x` Unyielding) and grants for **`8.0s`**:
       - **`+50%` Global Impact** (`impact_modifier = 0.50` — melee & ranged stagger)
       - **`+50%` Melee Cleave** (`max_melee_hit_mass_attack_modifier = 0.50`)
       - **🔥 UNDOCUMENTED `+50%` RANGED CLEAVE** (`ranged_max_hit_mass_attack_modifier = 0.50` — line 1200 of `dauntless_buff_templates.lua`!)

---

### God Emperor's Beacon Keystone Modifiers (6 Nodes — 1 Lock Pair)

| # | Modifier Name & Lua ID | Coords & Locks | In-Game Tooltip | Actual Code Math & Hidden Interactions |
| :---: | :--- | :---: | :--- | :--- |
| **10** | **Pious Scorn**<br>`dauntless_keystone_radiance_holy` | `(1025, 2225)`<br>**Locks:** *Burning Light* | *Radiating Causes Enemies in Close Range to be Smited with 1 stacks of Sanctification, increased by 1 per 10 Faith used.* | Queries **`12.5m`** (`RANGE.CLOSE` — **wider than the `8m` push!**) and applies `1 + floor(faith_spent / 10)` stacks of Sanctification (`holy`) to **every enemy in `12.5m`**:<br>• `15` Faith (*Stakethrower*): **`2` stacks**<br>• `20–25` Faith (*Whip / Blade / Shield / Double-Tag*): **`3` stacks**<br>• `35` Faith (*Grenade*): **`4` stacks**<br>• `50` Faith (*Broadcaster*): **`6` stacks**<br>• `65` Faith (*Shield of Aversion*): **`7` stacks**<br>• `75` Faith (*Chirurgeon's Tools*): **`8` stacks**<br>• `100` Faith (*Icon of Purity*): **`11` stacks**! |
| **11** | **Divine Weapon**<br>`dauntless_keystone_radiance_damage_vs_burn_holy` | `(1115, 2225)`<br>No Lock | *+10% Damage vs enemies affected by Burning or Sanctification. Increased by 0.5% per stack of Radiance.* | Grants permanent `+10%` `damage_vs_burning` + `+0.5%` per active Radiance stack = **up to `+22.5%` Global Damage (Melee, Ranged, Explosions & DoTs)** at `25` stacks against any enemy with `keywords.burning` (covers **Sanctification, Flamer burn, Melta burn, Soulblaze, and ground fire**!). *(Unlocked sideways via Pious Scorn or Burning Light. Drops back to `+10%` base when stacks are consumed until rebuilt.)* |
| **12** | **Burning Light**<br>`dauntless_keystone_radiance_burn` | `(1205, 2225)`<br>**Locks:** *Pious Scorn* | *Radiating Causes Enemies in Close Range to have 2 stacks of Burn applied to them. In addition you get 100% Impact on the pushing effect of God Emperor's Beacon.* | Applies `2` stacks of standard Burn (`"flamer_assault"`) to all enemies within **`12.5m`** (`RANGE.CLOSE`) AND **doubles (`2.0x` `target_power_level`) the `8.0m` Radiate explosion's stagger impact**, bowling over mixed elite packs! Also satisfies `"flamer_assault"` checks on *Revitalising Aura* and *Sanctified Restoration*. |
| **13** | **Revitalising Aura**<br>`dauntless_keystone_radiance_stamina_toughness_on_kill` | `(1025, 2345)`<br>No Lock | *Killing an enemy affected by Burning or Sanctification Replenishes 5% Toughness and 10% Stamina to you, and 2.5% Toughness and 5% Stamina to Allies in Coherency.* | Triggers on **your kills** (`proc_events.on_kill`, melee, ranged, or DoT kill credited to you) when the victim had `"holy"` OR `"flamer_assault"`. Instantly restores **`5%` Toughness + `10%` Stamina** to you and **`2.5%` Toughness + `5%` Stamina** to all non-companion allies in Coherency.<br>• **⚠️ Burn-Type Caveat:** Like *Sanctified Restoration*, hardcodes `current_stacks("flamer_assault") > 0` + `"holy"`, so Melta Burn / Soulblaze alone won't trigger it without Sanctification or Flamer burn! |
| **14** | **Reverberations of Faith**<br>`dauntless_keystone_radiance_linger` | `(1115, 2345)`<br>No Lock | *The Damage Resistance and Faith Regeneration Speed bonuses of God Emperor's Beacon, linger for 8s after Radiating.* | **🔥 S-TIER DOUBLE-DIPPING INTERACTION:** Applies a separate `8.0s` buff (`dauntless_keystone_radiance_stacks_linger`) granting `25%` DR (`0.75x`) and `+37.5%` Faith Regen.<br>Because it is a **distinct buff template** from `dauntless_keystone_radiance_stack`, **newly rebuilt Radiance stacks during those 8 seconds STACK ON TOP OF IT**—reaching up to **`1 - (0.75 × 0.75) = 43.75%` All-Damage Resistance and `+75.0%` Faith Regen Speed** when you cleave right back to 25 stacks after Radiating! |
| **15** | **God Emperor Guide Me**<br>`dauntless_keystone_radiance_attack_speed` | `(1205, 2345)`<br>No Lock | *Radiating also grants you +10% Attack Speed for 8s* | Grants `stat_buffs.attack_speed = +0.10` (**`+10%` Melee & Ranged Attack Speed**) for **`8.0s`** upon Radiating, accelerating how fast you cleave back up to 25 stacks during *Reverberations of Faith*! |

---

## 4. Deep-Middle Passives (`y = 2465 → 2945` — 10 Nodes)

### [Node 16] Expert Duellist
- **Lua Talent / Buff ID:** `dauntless_passive_stacking_block_cost_reduction` · **Coords:** `(935, 2465)` *(Mid-Left Bypass Rail)*
- **Connections:** **In:** *Lethal Proximity*, *Blessed Constitution* ↔ **Out:** *Blessed Constitution*, *My Faith is Unbreakable*, *Unkillable*
- **In-Game Tooltip:**
  > *Gain 5 stacks of -10% Block Cost. Blocking spends one stack. Refresh all stacks after 5s of no blocking.*
- **Actual Code Effect & Hidden Mechanics:**
  - **🔥 MAJOR UNDOCUMENTED BUFF IN LUA (`+5%` TOUGHNESS ON EVERY BLOCK!):**
    Line 1707 of `dauntless_buff_templates.lua` executes **on every `on_block` event**:
    ```lua
    Toughness.replenish_percentage(template_context.unit, 0.05, false, "dauntless_talent")
    ```
    **The English tooltip completely omits this!** Every blocked attack (melee **or** ranged gunfire blocked with *Novitiate Blade & Shield*!) **restores `5%` Max Toughness—even after all 5 Block Cost stacks are spent (`0` stacks)**!! *(Against a Gunner or Shotgunner burst on your shield, blocking 10 bullets instantly refills `50%` Toughness while also pumping flat Toughness to your team via **Shared Boon**!)*
  - **Block Cost Math:** Multiplicative `0.9^N` (`5` stacks = **`-40.95%` Block Cost** → `-34.39%` → `-27.1%` → `-19.0%` → `-10.0%`). Each block resets the `5.0s` recharge timer; `5.0s` without blocking restores all `5` stacks at once.

---

### [Node 17] Blessed Constitution
- **Lua Talent / Buff ID:** `dauntless_passive_wound_bonus` · **Coords:** `(1115, 2465)`
- **Connections:** **In:** *Revitalising Aura*, *Reverberations of Faith*, *God Emperor Guide Me*, *Expert Duellist*, *Sanctified Retribution* → **Out:** *Expert Duellist*, *Sanctified Retribution*, *My Faith is Unbreakable*, *Sanctified Protection*
- **In-Game Tooltip:**
  > *+1 Wound. Gain 2.5% Damage Resistance per Max Wound.*
- **Actual Code Effect & Hidden Mechanics:**
  - Adds `+1` Max Wound and dynamically computes `damage_taken_multiplier = 1 - (0.025 × max_wounds)` every frame (`update_func` reads live `health_extension:max_wounds()`).
  - **Exact DR Totals by Difficulty & Curios (including Innate *Stirring Rhetoric* `+1` Wound):**
    - **Heresy / Damnation / Auric / Havoc (`2` base + `1` Aura + `1` Talent = `4` Wounds):** **`10.0%` permanent All-Damage Resistance** (`12.5%` / `15.0%` / **`17.5%`** with `1 / 2 / 3` `+1 Wound` Curios!).
    - **Sedition / Uprising / Malice (`3` base + `1` Aura + `1` Talent = `5` Wounds):** **`12.5%` permanent All-Damage Resistance** (up to `20.0%` with `3` Wound Curios).
  - Also boosts **Uncorruptable**'s Corruption cleanse per tick (`+1` HP cleansed every 10s per extra Wound)!

---

### [Node 18] Sanctified Retribution
- **Lua Talent / Buff ID:** `dauntless_passive_sanctification_toughness_damage_taken` · **Coords:** `(1295, 2465)` *(Mid-Right Bypass Rail)*
- **Connections:** **In:** *Sanctified Punishment*, *Blessed Constitution* ↔ **Out:** *Blessed Constitution*, *Sanctified Protection*, *Shield of Faith*
- **In-Game Tooltip:**
  > *Taking damage generates 15% Toughness over 5s, and Smites the attacker with 3 Stacks of Sanctification.*
- **Actual Code Effect & Hidden Mechanics:**
  - Procs on **any Toughness or Health damage > 0** (`damage_amount > 0 OR toughness_damage_amount > 0`, `allow_proc_while_active = true`), regenerating **`3.0%` Max Toughness/sec for `5.0s`** (`15%` total, refreshing pool to `15%` on every hit).
  - **Infinite-Range Ranged Counter-Smite:** `proc_func` applies `3` stacks (`3s`) of Sanctification (`holy`) directly to `params.attacking_unit` with **zero range limit**! If a Gunner, Shooter, Reaper, or Sniper tags your Toughness from 50m away, they are immediately Smited with `3` stacks of Sanctification!

---

### [Node 19] My Faith is Unbreakable
- **Lua Talent / Buff ID:** `dauntless_passive_block_unblockables_with_ability_resource` · **Coords:** `(1025, 2585)`
- **Connections:** **In:** *Expert Duellist*, *Blessed Constitution*, *Sanctified Protection* ↔ **Out:** *Sanctified Protection*, *Accusing Oratory*, *Protective Mantra*
- **In-Game Tooltip:**
  > *You are now able to block otherwise unblockable Melee Attacks, at the cost of 10 Faith. These blocks have -50% Block Cost. In addition, Health Damage Taken is limited to 75.*
- **Actual Code Effect & Hidden Mechanics:**
  - **Havoc 40 Cornerstone — Two Independent Mechanics in 1 Point:**
    1. **Block Unblockable Melee Overheads (`10` Faith + `0.5x` Stamina Cost):** Lets **any melee weapon** (not just shields!) block Crusher overheads, Mauler overheads, Plague Ogryn slams, Chaos Spawn slams, and Captain melee slams as long as you have `≥ 10` Faith and Stamina to absorb the halved block cost. *(Does not block disables like Nets, Hounds, or Mutant/Spawn grabs.)*
       - **Smart Threshold Design:** `10` Faith **does** trigger *Hardened Warrior* (`15%` Toughness over 5s), *Expert Duellist* (`5%` instant Toughness), *God Emperor's Beacon* (`+1` Radiance stack), and *Beatific Ballistics*—while staying **below `15` Faith** so it won't prematurely detonate your `25` Radiance stacks!
    2. **Always-On `75` Max Health Damage Cap (`max_health_damage_taken_per_hit = 75`):** Active **24/7 even when not blocking and even at `0` Faith**! Clamps the final real Health damage of any single hit (Sniper shot, unblocked Crusher overhead, Poxburster blast) to at most **`75` HP** (`37.5%` of your `200` base HP).

---

### [Node 20] Sanctified Protection
- **Lua Talent / Buff ID:** `dauntless_passive_sanctification_defense` · **Coords:** `(1205, 2585)`
- **Connections:** **In:** *Blessed Constitution*, *Sanctified Retribution*, *My Faith is Unbreakable* ↔ **Out:** *My Faith is Unbreakable*, *Accusing Oratory*, *Uncorruptable*
- **In-Game Tooltip:**
  > *For each enemy affected by Sanctification or Burning within 12.5m range, gain 3% Toughness Damage Reduction, up to a maximum of 15%.*
- **Actual Code Effect & Hidden Mechanics:**
  - Scans `12.5m` every `0.25s`, granting linear TDR `1 - min(N × 0.03, 0.15)` (**`15.0%` TDR at `5` enemies**).
  - **✅ Uses `has_keyword(keywords.burning)` (Better Than *Sanctified Restoration*!):** Because line 2170 checks `enemy_buff_extension:has_keyword(keywords.burning)`, **it counts EVERY burn/holy type in the game**: Sanctification (`holy`), Flamer/Hand Flamer burn (`flamer_assault`), **Meltagun's Melta Burn**, **Psyker's Soulblaze**, and ground/barrel fire!

---

### [Node 21] Accusing Oratory
- **Lua Talent / Buff ID:** `dauntless_passive_double_tag_taunt` · **Coords:** `(1115, 2705)`
- **Connections:** **In:** *My Faith is Unbreakable*, *Sanctified Protection* → **Out:** *Protective Mantra*, *Uncorruptable*
- **In-Game Tooltip:**
  > *Double tagging an Enemy will Stagger and Taunt them, making them only attack you for 15s. Take 25% less Damage from Taunted Enemies for the duration. Cost: 25 Faith.*
- **Actual Code Effect & Hidden Mechanics (`dauntless_double_tag_settings.lua`, `dauntless_double_tag_templates.lua`):**
  - Double-tapping Tag on any enemy while holding `≥ 25` Faith (falls back to a free standard tag if `< 25` Faith) consumes **`25` Faith**:
    - Forces an immediate **`1.0s` light stagger** (`Stagger.force_stagger`, even at long range!) unless already taunted by you.
    - Applies `dauntless_taunted` for **`15.0s`** (explicitly strips and overrides Ogryn's `"taunted"` buff if present so the enemy switches aggro onto you; forces ranged Gunners/Shootists into melee or focused aggro depending on breed behavior).
    - Grants you `damage_taken_vs_taunted = -0.25` (`max_stacks = 1`) for **`15.0s`** while the tag is active (reduces both Toughness and Health damage from taunted targets; additive with enemy damage buffs).
  - **🔥 Ranged On-Demand Radiate & Faith-Spend Trigger:** Spending `25` Faith via Double-Tag has **no cast animation** (usable mid-swing, mid-block, or mid-reload!) and satisfies **every Faith-spend trigger in the tree** (*God Emperor's Beacon* Radiate [`≥ 15`], *Pious Scorn* [`3` stacks AoE Sanctification], *Hardened Warrior* [`≥ 10`], *Beatific Ballistics* [`≥ 10`], and *Conduit of His Will*)—even on **0-Act-of-Faith builds**!

---

### [Node 22] Protective Mantra
- **Lua Talent / Buff ID:** `dauntless_passive_power_level_and_damage_reduction_on_corruption_heal` · **Coords:** `(1025, 2825)`
- **Connections:** **In:** *My Faith is Unbreakable*, *Accusing Oratory*, *Uncorruptable* ↔ **Out:** *Uncorruptable*, *Unkillable*
- **In-Game Tooltip:**
  > *When suffering Corruption, gain +10% Damage Resistance for 10s. When healing Corruption, gain +10% Strength for 10s.*
- **Actual Code Effect & Hidden Mechanics:**
  - Two independent `10.0s` buffs (`max_stacks = 1`, refresh on re-proc):
    - **Taking Corruption (`params.permanent_damage > 0`):** Grants `damage_taken_multiplier = 0.90` (**`10%` All-Damage Resistance**) for `10.0s` (procs immediately on Poxwalker/Hound/Mutant/Beast/Daemonhost/Tox/Grimoire corruption ticks).
    - **Healing Corruption (`actual_heal_amount > 0` of a permanent heal type):** Grants `power_level_modifier = +0.10` (**`+10%` Global Strength**) for `10.0s` (procs off *Uncorruptable*, *Purifying Fumes*, *Blessed Salve*, Medicae Stations, and Medipacks with Field Improvisation!).

---

### [Node 23] Uncorruptable
- **Lua Talent / Buff ID:** `dauntless_passive_corruption_heal_on_interval` · **Coords:** `(1205, 2825)`
- **Connections:** **In:** *Sanctified Protection*, *Accusing Oratory*, *Protective Mantra* ↔ **Out:** *Protective Mantra*, *Shield of Faith*
- **In-Game Tooltip:**
  > *Every 10 seconds, heal Corruption equal to your total amount of Wounds from your current Wounds, at the cost of 5 Faith.*
- **Actual Code Effect & Hidden Mechanics:**
  - Ticks every **`10.0s`**. Checks two guards before spending any Faith:
    1. `has_enough_ability_resource >= 5`
    2. `can_heal_some_amount(..., clamp_heal_to_current_wound = true)` — **if your current active Wound has `0` Corruption (or only previously broken Wounds are corrupted), it spends `0` Faith!**
  - Cleanses **`1 × max_wounds` Corruption** (`3` HP per 10s at default Damnation wounds, `4` HP per 10s with *Blessed Constitution*, up to `7` HP per 10s with 3 Wound Curios) strictly within your current unbroken Wound.
  - **🔥 Automatic `+10%` Strength Synergy with *Protective Mantra*:** Whenever you have recoverable Corruption (or carry a Grimoire, whose periodic corruption ticks get continually shaved back!), *Uncorruptable* heals every `10.0s` and *Protective Mantra*'s `+10%` Strength lasts `10.0s`—giving **100% hands-free `+10%` Strength** while recovering!

---

### [Node 24] Unkillable
- **Lua Talent / Buff ID:** `dauntless_passive_unkillable_revive` · **Coords:** `(935, 2945)`
- **Connections:** **In:** *Expert Duellist*, *Protective Mantra*, *Shield of Faith* ↔ **Out:** *Shield of Faith*
- **In-Game Tooltip:**
  > *Whenever you or an Ally in Coherency are revived, you restore 25 Faith to yourself and grant the revived target Unkillable for 6s.*
- **Actual Code Effect & Hidden Mechanics:**
  - Listens to `proc_events.on_ally_assist_done` where the rescued player (`assisted_unit`) is inside your Coherency (`in_coherence_units()`, which **includes yourself** when a teammate revives you, and **anyone revives an ally within your `8m` [`12m` with *Beacon of Virtue*] Coherency**—you don't even have to be the person performing the revive!).
  - Also fires on **allied assist rescues** (un-netting a Trapper victim or pulling an ally up from a ledge, not just knockdown revives!), restoring **`25` flat Faith** to you and granting `keywords.unkillable` for **`6.0s`** to the rescued operative so they can't be instantly re-downed on stand-up.
  - **⚠️ Confirmed Bug Interaction:** As documented in Phase 2, instant revives/un-nets performed via **Chirurgeon's Tools** set `force_assist = true` and bypass `on_ally_assist_done`, failing to proc *Unkillable*. Standard manual revives/rescues proc it 100% reliably.

---

### [Node 25] Shield of Faith
- **Lua Talent / Buff ID:** `dauntless_passive_reduced_damage_taken_based_on_current_ability_resource` · **Coords:** `(1295, 2945)`
- **Connections:** **In:** *Sanctified Retribution*, *Uncorruptable*, *Unkillable* ↔ **Out:** *Unkillable*
- **In-Game Tooltip:**
  > *Gain 2% Damage Reduction for every 10 Faith you currently have, up to a maximum of 20%.*
- **Actual Code Effect & Hidden Mechanics:**
  - Dynamically grants `num_stacks = clamp(floor(remaining_faith / 10), 0, 10)` → `damage_taken_multiplier = 1 - 0.02 * num_stacks` (**up to `20.0%` linear All-Damage Reduction to BOTH Toughness and Health at `≥ 100` Current Faith**!).
  - **🔥 S-Tier Synergy with `+50` Max Faith Nodes (*Revered Reliquae* / *Path of the Reliquarius*):**
    Because `Shield of Faith` checks **flat Faith (`100` Faith = max `10` stacks)** rather than `%` of Max Faith, expanding your pool to **`150` or `200` Max Faith** creates a `50–100` Faith buffer where **you can cast *Neural Whip* (`20`), *Sanctification Grenade* (`35`), *Auto-Broadcaster* (`50`), or Weapon Specials (`15–20`) without losing a single percent of your `20%` All-Damage Reduction**!

---

## 5. Summary Cheat-Sheet: Middle-Branch Hidden Mechanics & Havoc Standouts

| Talent | Verdict / Tier | Must-Know Code Truth |
| :--- | :---: | :--- |
| **My Faith is Unbreakable** | **S+ Havoc Staple** | Always-on **`75` Max HP Damage Cap per hit** (even at 0 Faith!) + block Crusher/Boss overheads for `10` Faith & `-50%` block cost (doesn't eat Beacon stacks!). |
| **Expert Duellist** | **S+ Hidden Gem** | **Undocumented `+5%` Max Toughness restored on EVERY block (even at 0 stacks!)**, plus up to `-40.95%` block cost. |
| **Shield of Faith** | **S-Tier DR Anchor** | True **`20%` All-Damage Reduction (Toughness + Health)** at `≥ 100` flat Faith—stays pinned at `20%` if you bank `150–200` Max Faith! |
| **God Emperor's Beacon + Reverberations** | **S-Tier Frontline** | Ranged staggers & pushes build stacks; Radiate secretly gives **`+50%` Ranged Cleave**; *Reverberations* **stacks with newly rebuilt Radiance (`43.75%` DR / `+75%` Faith Regen)**! |
| **Blessed Constitution** | **A+ Passive DR** | `+1` Wound + **`10%` permanent All-Damage DR** at default 4 Wounds (`17.5%` with three `+1 Wound` Curios). |
| **Lethal Proximity** | **A+ Hybrid DPS** | Permanent **`+10%` Melee Damage** + **`+15%` Close Ranged Damage** (`≤ 12.5m`). |
| **Accusing Oratory** | **A+ Tactical Tool** | `25`-Faith instant `1s` stagger + `15s` Taunt (`-25%` damage taken) with **0 animation**, doubling as an on-demand ranged **Radiate** detonator! |
| **Sanctified Protection** | **A-Tier TDR** | Uses `keywords.burning`, so **Melta Burn & Soulblaze DO count** toward its `15%` TDR (`12.5m`). |
