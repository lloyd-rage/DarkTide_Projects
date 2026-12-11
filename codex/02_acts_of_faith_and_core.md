# Phase 2: Base Kit, Faith Economy, Sanctification Math & Upper Wheel (Acts of Faith)

> **Source Ground Truth:** Extracted from Patch `1.14.1` Lua scripts (`dauntless_archetype.lua`, `archetype_toughness_templates.lua`, `archetype_stamina_templates.lua`, `talent_settings_dauntless.lua`, `weapon_buff_templates.lua`, `dauntless_buff_templates.lua`, `dauntless_damage_profile_templates.lua`, `health_settings.lua`, and all `action_dauntless_*` / `dauntless_*` ability weapon templates), cross-referenced against community Auric/Havoc testing and official Fatshark bug reports.

---

## 1. Base Archetype Statistics (`dauntless_archetype.lua`)

| Stat Category | Parameter | Exact Code Value | Notes & Hidden Interactions |
| :--- | :--- | :--- | :--- |
| **Health & Wounds** | Base Max Health | **`200`** | Highest human-sized health pool tier (matches Zealot). |
| | Knocked-Down Health | **`1000`** | Standard downed HP pool. |
| | Base Max Wounds | **`2` (+ `1` Innate Aura = `3` effective)** | Base human wounds + innate *Stirring Rhetoric* global `+1` Wound (scales with difficulty base wounds). |
| | Max Gilded Health Cap | **`100`** (`max_golden_health`) | Temporary yellow HP buffer (granted by *Chirurgeon's Tools*, *Improved Revives*, etc.). Holds for a **10s grace period**, then decays at **1 every 0.5s** (`2/s`). |
| **Toughness** | Base Max Toughness | **`125`** | Defined in `ArchetypeToughnessTemplates.dauntless`. |
| | Melee Kill Recovery | **`5%` Max Toughness** (`0.05`) | Standard `6.25` Toughness restored per melee kill at base `125` Toughness. |
| | Coherency Regen | **`3.75 / 5.625 / 7.5` per sec** | For `1 / 2 / 3` allies in `8m` Coherency (`1.5s` out-of-slot delay). |
| | State Toughness Damage Multipliers | **Dodge: `0.5x` · Slide: `0.5x` · Sprint: `1.0x`** | Halves Toughness damage taken while mid-dodge or mid-slide; takes full `1.0x` Toughness damage while sprinting (unless modified by *Fleet of Foot*). Uses standard `ToughnessDepleted.spill_over`. |
| **Combat & Stamina** | Base Critical Strike Chance | **`5%`** (`0.05`) | Applies globally to melee and ranged attacks before weapon/talent modifiers. |
| | Base Stamina | **`2`** (+ weapon stamina bonus) | `0.75s` regen delay (`regeneration_delay = 0.75`), **`1.0` Stamina/sec** regen rate, `0.5x` sprint speed bonus multiplier at 0 Stamina. |
| | Dodge & Sprint | `ArchetypeDodgeTemplates.default` | Base `2.5m` dodge distance, `0.85s` consecutive dodge reset, `0.25s` melee lingering dodge window, `5.2 m/s` base sprint (`4.0 m/s` walk). |
| **Starting Slots (0 Points)** | Default Combat / Blitz Slots | **Empty (`dummy_ability_resource_pool`)** | Until you spend 1 or 2 points in the upper wheel on **Acts of Faith**, both ability slots hold dummy placeholders—you start with **0 active abilities** and **100 Faith**. |

> [!WARNING]
> **RTX 50-Series Crash Workaround (Community Technical Report):** Turning **OFF** *"Show Faith Bar at Crosshair"* in Interface Settings currently triggers an immediate `DXGI_ERROR_DEVICE_HUNG` crash on Nvidia 50-series GPUs when loading into a match or the Psykanium as a Novitiate. Keep the crosshair Faith bar toggled **ON**.

---

## 2. Innate Class Aura: *Stirring Rhetoric* (`dauntless_aura_base_02`)

Unlike traditional classes with three mutually exclusive Aura nodes midway down the tree, the Sisters Novitiate receives **Stirring Rhetoric** innately at Level 1 (`base_talents.dauntless_aura_base_02`), composed of **two completely separate internal buffs** with different range rules:

1. **Map-Wide `+1` Max Wound (`dauntless_aura_global_handler` → `dauntless_aura_global_effect`):**
   - **Does NOT require Coherency!** On spawn (`mission_buffs_event_player_spawned`), the server applies `extra_max_amount_of_wounds = +1` (`max_stacks = 1`) permanently to **every human player in the strike team**, regardless of how far apart they move.
   - **Stacking & Bot Quirk:** Because `max_stacks = 1`, running multiple Sisters Novitiate on a team still grants at most `+1` Wound total. Additionally, the code filters by `Managers.player:human_players()` / `is_human_controlled()`, so **AI bots do not receive the `+1` Wound**.
2. **Coherency Health-Damage Recuperation (`dauntless_aura_heal_recent_damage`):**
   - **Requires Coherency** (`coherency_id = "dauntless_coherency_aura"`, does not stack across multiple Novitiates).
   - **Trigger (`proc_events.on_damage_taken`):** Whenever an operative in Coherency (including yourself) takes **real Health damage** (`params.damage_amount > 0` — Toughness and Gilded Health hits do not proc it), **20%** (`heal_percentage = 0.2`) of that Health damage is queued into a multi-slice HoT ring buffer.
   - **Tick Math:** Heals linearly over **16 seconds** (`duration = 16`), ticking every **`0.041666s` (24 ticks/sec)** via `heal_types.heal_over_time_tick`. Multiple hits track their 16s decay windows independently across slices. Cannot heal past permanent Corruption.

---

## 3. The Faith Resource Economy (`ability_resource_defaults`)

- **Base Capacity:** **`100` Faith** (`base_max_resource = 100`). Can be expanded by lower-tree passives/keystones.
- **Base Passive Regeneration:** **`1.0` Faith / second** (`base_resource_regen_per_second = 1`).
- **No Cooldowns:** Acts of Faith have **zero cooldown timers**. As long as `current_faith >= faith_cost`, they can be cast or chained back-to-back immediately.
- **How Faith Regeneration Modifiers Stack:**
  - `stat_buffs.combat_ability_resource_regen_modifier` (e.g., `+50%` from *Inspiring Sacrifice.*) and Curio **+4% Combat Ability Regeneration** perks stack **additively** in the regen multiplier bucket:
    $$\text{Faith/sec} = 1.0 \times \left(1 + \sum \text{regen\_modifiers}\right)$$
  - Percentage Faith restores (such as *Unshakeable Faith*'s `1%` per hit via `restore_ability_resource_percentage`) scale with your **modified Max Faith** (so at `150` Max Faith, `1%` = `1.5` Faith per hit), whereas flat Faith restores add raw points directly.

---

## 4. Sanctification (`templates.holy`) — Complete Code Formula & Quirks

> **Terminology Note ("Smite"):** Whenever a Sisters Novitiate talent or penance says **"Smite an enemy"**, it simply means **"inflict stacks of Sanctification (`holy`)"**. It has no mechanical link to Psyker's *Smite* Blitz.

Defined in `scripts/settings/buff/weapon_buff_templates.lua` (`templates.holy`):

| Property | Exact Code Value | Mechanical Consequence |
| :--- | :--- | :--- |
| **Internal Buff ID** | `"holy"` (`minion_only`) | Applied exclusively to enemy minions (cannot affect players). |
| **Hidden Engine Keyword** | **`buff_keywords.burning`** | **CRITICAL SYNERGY:** Sanctification legally counts as **Burning**! Any talent, weapon blessing, or stat checking `keywords.burning`, `damage_vs_burning`, or `rending_vs_burning_multiplier` activates on Sanctified enemies *(unless a talent explicitly hardcodes `current_stacks("flamer_assault")`, which we flag per node in Phases 3–5)*. |
| **Max Stacks & Decay** | **`20` Stacks Max** (`1` stack = `1.0s`) | `duration = 1.0s`, `interval = 1.0s`, `interval_stack_removal = true`, `refresh_duration_on_stack = true`. Loses `1` stack every `1.0s` (max `20s` total duration). *(Note: A few passive scripts locally check `max_stacks = 30`, but `templates.holy` hard-clamps `max_stacks_cap = 20`.)* |
| **Stack Scaling Rule** | **Stacks ONLY extend duration** | Having `20` stacks deals the **exact same damage per second** as `1` stack—stacks purely act as a 1-second-per-stack countdown timer! |
| **Tick Interval & Damage** | **Every `1.0s`: `2.5%` Current HP (Capped at `200`)** | Each `1.0s` server tick executes:<br>`power_level = clamp(current_health * 0.025, 0, 200)`<br>using `DamageProfileTemplates.dauntless_holy_damage` (`damage_types.holy`). *(Note: `HOLY_INTERVAL = 0.4` is assigned to `template_data.attack_interval` but never read by `interval_func`; actual tick rate is `1.0s`.)* |

### Why Sanctification Plateaus Against Bosses (The `8,000 HP` Ceiling)
Because `power_level` is clamped to `max_power_level = 200` and `200 / 0.025 = 8,000`:
- Against enemies below `8,000` current HP (Trash, Shooters, Ragers, Gunners, Maulers, Crushers, Reapers), Sanctification scales dynamically at **2.5% of remaining HP per second** (slowing down exponentially as the enemy weakens).
- Against Monstrosities, Captains, and Havoc-buffed bosses (`40,000–80,000+ HP`), Sanctification hits the **`200` power cap (~200 DPS)** instead of dealing true 2.5% HP (`1,000–2,000 DPS`). Treat Sanctification primarily as a **universal debuff activator** (unlocking Rending, Toughness DR, Toughness regen, and `burning` bonuses) rather than a primary boss-killing DoT.

---

## 5. Upper Wheel Deep Dive: All 6 Acts of Faith & 19 Modifiers

Players may equip **up to 2** Acts of Faith (`1` talent point each, slotted freely into Combat Ability and/or Blitz keys), or run **1 or 0** to save talent points and trigger low-ability synergies.

---

### Spoke 1: Sanctification Grenade (`dauntless_ability_holy_grenade`) — Far-Left `(609, 1059)`
- **Faith Cost:** **`35` Faith** · **Tree Point Cost:** `1`
- **In-Game Tooltip:**
  > *Throw a grenade of pressurised holy water that explodes after a short delay, leaving a cloud of holy vapour in the air for 15 seconds. The vapour will Smite Enemies who enter with 1 stack(s) of Sanctification every 0.5s, up to a maximum of 10 stacks. Throwing the grenade at fires on the ground will immediately extinguish the flames. Cost: 35 Faith.*
- **Exact Lua Mechanics (`player_projectile_templates.lua`, `player_grenade_explosion_templates.lua`, `weapon_buff_templates.lua`):**
  - **Fuse & Throw:** `1.7s` max air fuse, shortening to **`0.45s` on surface impact** (`impact_triggered = true`). Supports both overhand and underhand throws (`0.8s` wield-to-aim chain).
  - **Instant Fire Extinguish:** `detonate_on_liquid_types = { [LiquidTypes.fire] = true }` causes **instant `0s` detonation** upon touching Bomber fire, Flamer fire, or barrel fire, clearing a **`6m` radius** of fire (`clear_liquid = true`) and even extinguishing Grudge Mark Combustion trails (`grudge_marks_buff_templates.lua`).
  - **Initial Blast:** `6m` explosion radius (`1.5m` close high-damage inner radius), `static_power_level = 500`, `10m` area suppression (`suppression_value = 4`).
  - **Holy Vapor Cloud (`dauntless_in_holy_vapor`):** `6m` radius fog lasting **`15s`**. Ticks every **`0.5s`**, adding `1` stack of Sanctification (`holy`) up to a **vapor-specific cap of `10` stacks** (at `10` stacks it refreshes duration; if an enemy already has `>10` stacks from another source, the vapor will neither add stacks nor refresh until they decay to `10`).

#### Sanctification Grenade Modifiers (3 Nodes — No Locks)

| Node Name & Lua ID | In-Game Tooltip | Actual Code Mechanics & Hidden Quirks |
| :--- | :--- | :--- |
| **Purifying Fumes**<br>`dauntless_ability_holy_grenade_cleanse`<br>`(410, 935)` | *Allies touched by the cloud of holy vapor heal up to 25 Corruption from their current Wound over 20s. This can only trigger once for each Ally per grenade.* | Applies sticky buff `dauntless_holy_grenade_corruption_cleanse` on entering the `6m` cloud (**works on yourself and allies**; you do **not** need to stay inside the cloud once touched!). Heals `1.25` permanent damage/sec for `20s` (`25` total) via `reduce_permanent_damage`—**cannot cross broken Wound boundaries**, only cleanses Corruption within your current active Wound. |
| **Obscuring Incense**<br>`dauntless_ability_holy_grenade_smoke`<br>`(395, 1085)` | *The vapor cloud now blocks line of sight for most enemies and reduces the sight range of enemies inside it.* | Activates `block_line_of_sight_special_rule` on the `smoke_fog` volume and grants `buff_keywords.concealed` (`dauntless_in_holy_vapor`) to operatives inside. Uses the exact same LoS occlusion system as Veteran's Smoke Grenade (forces Gunners/Reapers/Snipers to reposition or hold fire, though Specials already mid-lock or enemies inside melee range still engage). |
| **Sanctification Blast**<br>`dauntless_ability_holy_grenade_condemning`<br>`(395, 1234)` | *Sanctification Grenade deals +100% Damage and +75% Stagger against Infested and Unyielding Enemies when exploding.* | Grants `holy_grenade_condemning_damage = +1.0` and `holy_grenade_condemning_impact = +0.75` (additive multipliers). **Applies strictly to the initial `6m` detonation blast** against Infested (Poxwalkers, Groaners, Hounds, Bursters) and Unyielding (Reapers, Bulwarks, Monstrosities)—does **not** buff Sanctification DoT ticks. |

---

### Spoke 2: Neural Whip (`dauntless_ability_whip`) — Upper-Left `(700, 776)`
- **Faith Cost:** **`20` Faith** · **Tree Point Cost:** `1`
- **In-Game Tooltip:**
  > *Crack a Neural Whip in a wide arc. Enemies hit are Staggered, and become Electrocuted for 2 seconds if they are close enough. Can be used multiple times to repeatedly chain attacks. Cost: 20 Faith.*
- **Exact Lua Mechanics (`action_dauntless_whip.lua`, `dauntless_whip.lua`, `dauntless_damage_profile_templates.lua`):**
  - **Range & Arc:** Sweeps horizontally across a **`6.25m` radius** (`RANGE.CLOSE / 2 = 12.5 / 2`) with `dot = 0.55` (**`±56.6°` = `113.3°` total horizontal cone**). Alternates left-to-right and right-to-left swings; chainable every **`0.4s`** (`MIN_CHARGE_TIME = 0.4s`, `0.26s` wave travel time). Movement speed slows briefly to `0.4x → 0.8x → 1.0x` over `0.75s` (`uninterruptible = true` during wield/aim).
  - **Ignores Shields & Stagger Reduction:** `damage_templates.dauntless_whip` sets **`ignore_shield = true`** and **`ignore_stagger_reduction = true`** (`power_distribution: attack = 75, impact = 75`, `1.0x` vs Carapace/Unyielding). **Cracks straight through Bulwark shields** to stagger and electrocute them!
  - **Distance Power Falloff:** Power scales via `easeInCubic` from **`100%` within `0.94m`** (`0.15 * range`) down to **`25%` at `6.25m`**.
  - **Electrocution ("if they are close enough"):** `shocking.distance = 10m`, which is *larger* than the `6.25m` whip reach! Thus **100% of enemies hit by baseline Neural Whip are always close enough to be Electrocuted** for **`2.0s`** (`dauntless_whip_electrocution`, sticky stagger ticks every `0.3–0.8s`, `2.0x` impact vs Flak, `1.5x` vs Carapace).
  - **Dead-Code Bug (`3m` 360° Check):** Line 342 of `action_dauntless_whip.lua` checks `if (shout_dot < dot or distance_squared < 9)` (`3m` point-blank 360° grace hit), *but* line 346 immediately gates execution behind `if is_valid_hit` (`shout_dot < dot`), accidentally disabling the `3m` 360° check.

#### Neural Whip Modifiers (4 Nodes — 1 Mutual-Exclusion Pair)

| Node Name & Lua ID | In-Game Tooltip | Actual Code Mechanics & Hidden Quirks |
| :--- | :--- | :--- |
| **Whip Into Frenzy**<br>`dauntless_ability_whip_allies`<br>`(647, 537)` | *Allies hit by your Neural Whip are gently encouraged, gaining +5% Attack Speed and +10% Stamina Regeneration Speed, as well as becoming Stun- and Suppression-immune for 10s. Stacks 3 times. Stacks drop off one at a time.* | Applies `dauntless_ally_hit_by_whip` to **allies inside your whip cone** (**does NOT buff yourself**). At `3` stacks (60 Faith spent): **`+15%` Attack Speed**, **`+30%` Stamina Regen**, plus full Stun & Suppression immunity. Uses `refresh_duration_on_stack = false` and `refresh_duration_on_remove_stack = true`, so 3 quick lashes give up to `30s` total decayed uptime (`10s` at 3 stacks → `10s` at 2 stacks → `10s` at 1 stack). |
| **Pin-Point Lash**<br>`dauntless_ability_whip_focused_attacks`<br>`(567, 617)`<br>*(Locks: Chastising Neural Whip)* | *Your attacks with Neural Whip are now more focused and narrow, dealing increased Damage and Stagger. Additionally, instead of being shocked, enemies hit receive 6 stacks of Bleed.* | Tightens cone from `113.3°` (`dot = 0.55`) down to **`36.4°`** (`narrow_dot = 0.95`, `±18.2°`), halves wave travel time (`0.13s`), and swaps profile to `dauntless_whip_flay` (**Attack `75 → 125` [+66.7%], Impact `75 → 150` [+100%]**, plus higher armor impact multipliers: `1.25x` Flak/Maniac, `1.75x` Unyielding).<br>**⚠️ Crowd-Control Tradeoff:** Completely **removes the 2s Electrocution sticky-stun**, replacing it with `6` Bleed stacks. |
| **Invigorating Lashes**<br>`dauntless_ability_whip_replenish_toughness`<br>`(501, 708)` | *Replenish 5% Toughness for every Target hit by Neural Whip. Up to 25% per attack.* | Restores `5%` Max Toughness per enemy hit (`cap: 25%` at `5` enemies) when the whip action finishes (`ActionDauntlessWhip.finish`). Counts enemy hits only (`self._num_hits`), not allies hit via *Whip Into Frenzy*. |
| **Chastising Neural Whip**<br>`dauntless_ability_whip_holy_debuff`<br>`(449, 809)`<br>*(Locks: Pin-Point Lash)* | *Instead of being shocked, Enemies hit by the whip receive 8 stacks of Sanctification.* | Keeps the wide `113.3°` cone and base `75/75` profile, applying `8` stacks (`8s`) of Sanctification (`holy`) per lash.<br>**⚠️ Community & Code Warning:** Because `self._buff_to_apply` overwrites `shocked_buff_template`, taking this node **strips away the 2s Electrocution stun**, noticeably weakening Neural Whip's lockdown against Rager/Crusher packs unless you specifically need fast AoE Sanctification triggers. |

---

### Spoke 3: Icon of Purity (`dauntless_ability_banner`) — Top-Left `(940, 602)`
- **Faith Cost:** **`100` Faith** (Full base pool!) · **Tree Point Cost:** `1`
- **In-Game Tooltip:**
  > *Place an Icon of Purity where you stand. You and all allies within direct line of sight of the icon replenish 10 Toughness every 1.2 seconds. Any excess Toughness replenished by the icon is added on top of your maximum Toughness instead, up to +100. After 30 seconds, the icon disappears. You can only place one icon at a time, and placing a new one will remove the previous. Cost: 100 Faith.*
- **Exact Lua Mechanics (`dauntless_banner_extension.lua`, `dauntless_banner_unit_template.lua`, `dauntless_buff_templates.lua`):**
  - **Line-of-Sight Check (No Hard Distance Cap in `talent_settings`):** Raycasts simple level geometry (`filter_simple_geometry`) from banner node `p_banner` to player `j_spine` or `j_head`. Enemy bodies do **not** block LoS—only walls, pillars, and floors!
  - **Toughness & `+100` Overshield Math:** Lasts **`30s`** (`25` ticks at `1.2s` intervals = up to `250` total Toughness generated per player!). Whenever an operative is at full Toughness, overflow adds stacks of `dauntless_banner_toughness_bonus` (`+10` flat Bonus/Yellow Toughness per stack, `max_stacks = 10` = **`+100` flat Overshield**).
  - **Graceful Overshield Decay:** `dauntless_banner_toughness_bonus` has `duration = 1.4s` (`interval + 0.2s`) and `refresh_duration_on_remove_stack = true`—so after the banner expires or you break LoS, **your `+100` bonus Toughness decays gently at `-10` every `1.4s` (lasting up to `14s` out of LoS)** rather than vanishing all at once!
  - **Multi-Novitiate Stacking:** Each Novitiate can maintain `1` active banner, and `dauntless_banner_buff` supports `max_stacks = 4` if multiple Novitiates drop banners simultaneously.

#### Icon of Purity Modifiers (3 Nodes — No Locks)

| Node Name & Lua ID | In-Game Tooltip | Actual Code Mechanics & Hidden Quirks |
| :--- | :--- | :--- |
| **Fear The God-Emperor**<br>`dauntless_ability_banner_vs_monsters`<br>`(1039, 368)` | *Monstrosities and Captains within direct line of sight of an Icon of Purity take +15% additional Damage. The bonus is increased to +30% if they are also within 10m of the Icon.* | Applies `dauntless_ability_banner_vs_monsters_damage_taken_multiplier` (`conditional_switch_stat_buff`) to enemy breeds tagged `monster`, `captain`, or `cultist_captain` (Beast of Nurgle, Chaos Spawn, Plague Ogryn, Daemonhost, Scab/Dreg Captains, Karnak Twins) while in geometry LoS of the Icon. Sets **`damage_taken_multiplier = 1.15` (`>10m`) or `1.30` (`≤10m`)**, multiplying **all team damage** (melee, ranged, DoTs, explosions)! |
| **Pious Rebuke**<br>`dauntless_ability_banner_shout`<br>`(903, 338)` | *Placing an Icon Smites nearby Enemies, Staggering and inflicting them with 5 stacks of Sanctification.* | Triggers `dauntless_banner_shout` in a **`5m` radius** on placement, forcing heavy stagger (`2.5s` forced stagger on non-already-staggered enemies; Captains/Twins stagger only when Void Shield is down) and applying `5` stacks (`5s`) of Sanctification (`holy`, penetrates shields). |
| **Inspiring Sacrifice.**<br>`dauntless_ability_banner_faith_return`<br>`(766, 398)` | *If an Operative takes Health Damage while an Icon of Purity is active, gain 50% Faith Regeneration Speed for 12s, even if the Operative is not within direct line of sight of the Icon.* | *(Note: Official English string includes the trailing period.)* While your Icon exists, `DauntlessBannerExtension` attaches an external listener to **all alive players map-wide (including yourself)**. Any real **Health damage** (`damage_amount > 0`) taken by you or any teammate grants you `+0.5` `combat_ability_resource_regen_modifier` (**`1.0 → 1.5` Faith/s**, additive with Curios) for `12s` (refreshes on repeat hits; `12s × +0.5/s = +6` extra Faith per proc window). |

---

### Spoke 4: Auto-Broadcaster (`dauntless_ability_buff_drone`) — Top-Right `(1237, 602)`
- **Faith Cost:** **`50` Faith** · **Tree Point Cost:** `1`
- **In-Game Tooltip:**
  > *Deploy an Auto-Broadcaster where you stand. While there are Enemies within 12.5m in front of it, the broadcaster projects a condemning sermon every 2s, staggering targets within its reach. After projecting 8 times, or after a total of 10 seconds have passed without targets in reach, the broadcaster disappears. Multiple broadcasters can be deployed at the same time. Cost: 50 Faith.*
- **Exact Lua Mechanics (`proximity_dauntless_area_buff_drone.lua`, `dauntless_damage_profile_templates.lua`):**
  - **Corridor Hitbox Geometry:** Forward-projected zone extending **`12.5m` straight ahead** (`broadphase_origin_forward_offset = 6.25m`, `proximity_radius = 6.25m`) and **`3m` left/right of center (`6m` total corridor width)**. Faces the direction you were looking when deployed!
  - **Paused Idle Timer + Bonus 9th Pulse (`proximity_dauntless_area_buff_drone.lua` lines 185 & 247):**
    - Base idle lifetime is **`10s`**, *but* whenever at least 1 enemy is inside the corridor, line 185 executes `self._life_time = self._life_time + dt`, **completely freezing the 10s idle timer**!
    - Fires its 1st pulse **instantly** (`first_pulse_delay = 0`, `0.75s` wave travel time) and repeats every **`2.0s`** for `8` charges (`14s` of active pulsing)—**AND** because `trigger_pulse_at_end_of_duration = true` (line 247), when the unit despawns (either after spending its 8th charge or timing out), **`destroy()` triggers one extra final pulse (up to 9 pulses total!)**.
  - **Stagger Profile (`damage_templates.dauntless_buff_drone`):** Deals **`0` damage** (`attack = 0`), pure kinetic stagger (`impact = 35`, **`2.0x` vs Carapace, `3.0x` vs Unyielding**, `no_immune_time_stagger_categories = { light, medium }`). Curiously, line 342 scales pulse power via `math.lerp(0.25, 1, normalized_distance)`, meaning stagger impact actually ramps **up** from `25%` at point-blank (`0m`) to `100%` at `12.5m`!
  - **No Deployment Cap:** Multiple broadcasters can be stacked simultaneously in choke points.

#### Auto-Broadcaster Modifiers (3 Nodes — 1 Mutual-Exclusion Pair)

| Node Name & Lua ID | In-Game Tooltip | Actual Code Mechanics & Hidden Quirks |
| :--- | :--- | :--- |
| **Admonishing Sermon**<br>`dauntless_ability_buff_drone_suppression`<br>`(1191, 368)`<br>*(Locks: Enfeebling Sermon)* | *With every projection, Auto-Broadcaster suppresses all Enemies within 12.5m of it, regardless of where it is facing.* | Unlike the directional `12.5m × 6m` stagger wave, every pulse emits a **full 360° `12.5m` radial suppression burst** (`suppression_value = 15`, `instant_aggro = true`, `suppression_falloff = true`), forcing Shooters/Gunners/Reapers behind or beside the pillar into cover. *(Note: At least 1 enemy still needs to enter the front corridor to trigger pulses!)* |
| **Pious Sermon**<br>`dauntless_ability_buff_drone_holy`<br>`(1300, 398)` | *Auto-Broadcaster smites Enemies with 2 stacks of Sanctification with every projection.* | Applies `2` stacks (`2s`) of Sanctification (`holy`) per pulse to all enemies hit in the forward corridor. Because pulses fire every `2.0s` while Sanctification decays at `1` stack/sec, a single broadcaster **builds `+1` net stack every `2s`** on targets pinned in a choke! |
| **Enfeebling Sermon**<br>`dauntless_ability_buff_drone_brittleness`<br>`(1410, 368)`<br>*(Locks: Admonishing Sermon)* | *Auto-Broadcaster adds 4 stacks of Brittleness to Elite Enemies with every projection.* | Applies `4` stacks of `rending_debuff` (**`10%` Brittleness per pulse**, `2.5%` per stack, stacking up to `16` stacks = **`40%` max global armor reduction** for the entire team after 4 pulses / `6s`) strictly to **Elite** enemies hit in the corridor (Crushers, Maulers, Ragers, Gunners, Shotgunners, Reapers, Bulwarks). |

---

### Spoke 5: Shield of Aversion (`dauntless_ability_prayer`) — Upper-Right `(1477, 776)`
- **Faith Cost:** **`65` Faith** · **Tree Point Cost:** `1`
- **In-Game Tooltip:**
  > *Utter a protective prayer. You and all Allies within 12.5m of you take 75% less Damage, become Unkillable and otherwise unable to become Incapacitated for 5 seconds. Praying again while it is already active will refresh the duration. Cost: 65 Faith.*
- **Exact Lua Mechanics (`action_dauntless_prayer.lua`, `dauntless_buff_templates.lua`):**
  - **Buff Effects (`templates.dauntless_prayer`, `5.0s` duration):**
    - **`75%` Damage Reduction** (`damage_taken_multiplier = 0.25`) — reduces **both Toughness damage AND Health damage** multiplicatively!
    - **`keywords.unkillable`** — Health cannot drop below `1 HP` (prevents death from any direct damage, sniper shot, crusher overhead, or barrel/burster hit).
    - **`keywords.undisableable`** — Complete immunity to **Pox Hounds, Trapper nets, Mutant grabs, Chaos Spawn grabs, Beast of Nurgle swallow, and Daemonhost execution grabs** while active! *(Does not free an ally who is already disabled prior to casting.)*

> [!CAUTION]
> **CRITICAL HIDDEN BLIND SPOT (`action_dauntless_prayer.lua` line 116):**
> Although the tooltip claims *"all Allies within 12.5m of you"*, the server checks:
> `dist_squared <= 12.5^2 AND dot >= -0.1` (relative to your flat camera look direction)!
> `arccos(-0.1) = 95.7°` (`191.5°` forward arc). **Any ally standing behind your back (`168.5°` rear blind spot) WILL NOT RECEIVE SHIELD OF AVERSION, even at 1m distance!** Always flick your camera so teammates are in your front hemisphere before pressing the ability!

#### Shield of Aversion Modifiers (3 Nodes — No Locks)

| Node Name & Lua ID | In-Game Tooltip | Actual Code Mechanics & Hidden Quirks |
| :--- | :--- | :--- |
| **Shield of Resolve**<br>`dauntless_ability_empowering_prayer`<br>`(1598, 549)` | *Shield of Aversion staggers nearby Enemies around the Operative, granting +20% Movement Speed, Stun Immunity and Suppression Immunity for the duration, and for 5s after.* | Applies `dauntless_empowering_prayer` (`5s + 5s = 10s` total duration) to **you AND every ally buffed by the cast**. On application/refresh, triggers a point-blank `dauntless_generic_explosion` stagger burst (`impact = 15`, `2x` vs Carapace/Maniac, `3x` vs Unyielding) centered on **each buffed operative individually**, plus `+20%` Movement Speed, Stun Immunity, and Suppression Immunity for `10s`. |
| **Unshakeable Faith**<br>`dauntless_ability_prayer_bubble`<br>`(1693, 661)` | *When you or an Ally is attacked while under the protection of Shield of Aversion, immediately regenerate 1% Faith. Up to 30% Faith can be regenerated per prayer.* | **⚠️ CONFIRMED LUA CODE BUG:** `dauntless_ability_prayer_bubble` is only attached as a personal `proc_buff` on **the Novitiate herself** (`proc_events.on_player_hit_received`), and `dauntless_prayer` on allies never forwards hit events back to the caster! **Attacks hitting protected Allies restore `0%` Faith**—only hits received directly by **you** (including blocked melee hits and ranged Toughness hits) restore `1%` of your Max Faith per hit (up to `30%` Max Faith = `30` Faith at base `100` pool, resetting its `30%` cap if you recast Prayer). |
| **Shield of Sanctification**<br>`dauntless_ability_prayer_holy`<br>`(1772, 790)` | *While under the protection of Shield of Aversion, and for 5s after, all attacks made by the Operative smites Enemies with 2 stacks of Sanctification.* | Applies `dauntless_prayer_holy` (`5s + 5s = 10s` total duration) to **you AND every ally buffed by the cast**. Every non-killing melee or ranged hit (`on_melee_hit OR on_ranged_hit` + `on_non_kill`) made by you or buffed teammates adds `2` stacks of Sanctification (`holy`) per hit—turning high-RoF teammate guns (Recon Lasgun, Autogun, Dual Stubbers) into instant `20`-stack Sanctification applicators! |

---

### Spoke 6: Chirurgeon's Tools (`dauntless_ability_syringe`) — Far-Right `(1569, 1059)`
- **Faith Cost:** **`75` Faith** · **Tree Point Cost:** `1`
- **In-Game Tooltip:**
  > *Equip a set of Chirurgeon's Tools. Use them on an Ally to grant them 100 Gilded Health, and yourself 25. Gilded Health is temporary. After 10 seconds, 1 Gilded Health is removed every 0.5 seconds. Cost: 75 Faith.*
- **Exact Lua Mechanics (`dauntless_syringe.lua`, `action_dauntless_syringe.lua`, `dauntless_lunge_templates.lua`, `health_settings.lua`):**
  - **Targeting & Luggable Drop:** Wields a medical injector targeting an alive ally within **`3m`** (`MIN_DISTANCE_FOR_LUNGE = 3`; cannot self-cast without an ally target). Automatically **drops any carried luggable** (battery/ammo canister) on use.
  - **Gilded Health (`golden_health`) Math:** Grants **`+100` Gilded Health** to the target ally and **`+25` Gilded Health** to yourself (`self_heal_multiplier = 0.25`, capped at `max_golden_health = 100`). Absorbs damage that bypasses/breaks Toughness before real Health is touched. Waits **`10.0s`** (`decay_grace_time = 10`), then decays at **`1` per `0.5s` (`2.0/s`)** (`50s` decay from `100 → 0`, `60s` total maximum lifetime!).
  - **UNDOCUMENTED INSTANT-REVIVE / RESCUE (`dauntless_syringe.lua` lines 50–53):**
    - If the target ally is in **any state requiring allied interaction help** (`PlayerUnitStatus.requires_allied_interaction_help`: **Knocked Down, Trapper-Netted, or Ledge-Hanging**—not dead/hogtied awaiting respawn), using Chirurgeon's Tools sets `assisted_state_input_component.force_assist = true`, **instantly reviving / un-netting / pulling them up with `0s` channel time** and granting them **`50` Gilded Health** (`percent_of_health_to_add_for_assisted_ally = 0.5`) while still giving yourself `25` Gilded Health!

> [!WARNING]
> **Confirmed Code Bug (*Chirurgeon's Tools* vs. *Unkillable* / *Improved Revives*):**
> Because `force_assist = true` bypasses the standard interaction system's `proc_events.on_player_assist_done` event, **reviving/rescuing an ally with Chirurgeon's Tools FAILS to trigger both the *Unkillable* talent (no 25 Faith refund / buff) and the *Improved Revives* talent**.

#### Chirurgeon's Tools Modifiers (3 Nodes — No Locks)

| Node Name & Lua ID | In-Game Tooltip | Actual Code Mechanics & Hidden Quirks |
| :--- | :--- | :--- |
| **Swift Response**<br>`dauntless_ability_syringe_dash`<br>`(1771, 935)` | *Using Chirurgeon's Tools on an Ally that is out of range will cause you to dash towards them instead, moving through enemies on the way.* | Unlocks long-range lock-on from **`3m` out to `21m`** (`max_lunge_distance = 21`, `lunge_template` cap `31m` if ally moves after lock-on, accelerating from `6 → 24 m/s` over `0.5s` and stopping `3m` from the ally to inject). Grants **`disable_minion_collision = true`** (phases straight through Crusher/Bulwark walls) and **`is_dodging = true`** (counts as an active dodge against melee/ranged fire during the dash)! |
| **Miraculous Recovery**<br>`dauntless_ability_syringe_group_heal`<br>`(1801, 1085)` | *When using Chirurgeon's Tools on an Ally, any other Allies within 5m are granted 25 Gilded Health as well.* | Queries `5m` around `target_unit` (excluding yourself and `target_unit`) and calls `_give_golden_health_to_unit(..., 25)` on every ally in range.<br>**🔥 Hidden Clutch Mechanic:** Because it invokes the exact same `_give_golden_health_to_unit` helper, **if multiple teammates are downed or netted within `5m` of your target, one injection INSTANTLY AoE-REVIVES / UN-NETS ALL OF THEM** (secondary revived allies receive `25 × 0.5 = 12.5` Gilded Health)! |
| **Blessed Salve**<br>`dauntless_ability_syringe_cleanse`<br>`(1771, 1235)` | *Chirurgeon's Tools heals 40 Corruption from all recipients' current Wounds over 8s.* | Applies `dauntless_ability_syringe_cleanse` (`5.0` permanent damage healed/sec for `8s` = `40` total within the current active Wound). Propagates to `5m` splash allies if *Miraculous Recovery* is taken.<br>**⚠️ Tooltip Discrepancy / Bug:** Despite saying *"all recipients"* and granting yourself `25` Gilded Health, `on_target_hit_func` explicitly excludes `player_unit`—**you NEVER cleanse Corruption on yourself** when casting Chirurgeon's Tools! |

---

## 6. Quick Comparison Matrix: All 6 Acts of Faith

| Act of Faith | Faith Cost | Modifiers | Primary Role | Standout Code Mechanic / Gotcha |
| :--- | :---: | :---: | :--- | :--- |
| **Neural Whip** | **`20`** | 4 *(1 Lock)* | Spammable CC / Ally AS Buff / Toughness Gen | Ignores Bulwark shields (`6.25m`, `113.3°`); *Pin-Point* & *Chastising* strip the `2s` Electrocution stun. |
| **Sanctification Grenade** | **`35`** | 3 | Fire Clear / Smoke LoS / Wound Cleanse / Area DoT | Instant-detonates & extinguishes ground fire (`6m`); vapor caps Sanctification at `10` stacks (`15s` cloud). |
| **Auto-Broadcaster** | **`50`** | 3 *(1 Lock)* | Choke Stagger / 360° Suppress / `+40%` Elite Brittleness | `10s` timer pauses while enemies are in its `12.5m × 6m` corridor; fires up to `9` pulses (`8` + `1` on expiry). |
| **Shield of Aversion** | **`65`** | 3 | Team `75%` DR + Unkillable + Undisableable (`5s`) | **Rear `168.5°` blind spot (`dot ≥ -0.1`)** misses allies behind you; *Unshakeable Faith* ignores ally hits. |
| **Chirurgeon's Tools** | **`75`** | 3 | `+100` Gilded HP / `21m` Dash Instant-Revive & Un-Net | Undocumented **`0s` instant revive/un-net** (+ `5m` AoE multi-revive!); skips self-cleanse & *Unkillable* proc. |
| **Icon of Purity** | **`100`** | 3 | `30s` LoS `+100` Yellow Toughness + `+30%` Boss Damage | LoS ignores enemy bodies; `+100` Overshield decays gently (`-10 / 1.4s`); `+15%/+30%` boss damage multiplies whole team. |
