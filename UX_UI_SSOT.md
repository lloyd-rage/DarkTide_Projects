# Sanctuary Vault — UX/UI Single Source of Truth (SSOT)

> **Scope:** Sisters Novitiate (`dauntless`) Skill Tree & Synergy Vault Web App (102 nodes + innate base kit, no Curios/weapons in V1).  
> **Status:** Locked v1.0 — Ready for Phase 1 implementation upon user approval.

---

## 1. Core Design Philosophy

1. **Zero Visual Clutter:** No spiderweb of synergy connector lines across the skill tree. All relationships are communicated through **color-coded pills**, **live counters**, and a **split dual-arc outer ring** on nodes.
2. **Everything Is Bidirectional (`Trigger ↔ Effect`):**
   - Every **Effect** explicitly lists all **Triggers** that can fire it.
   - Every **Trigger** explicitly lists all **Effects** (both **Active** and **Reactive**) it can produce.
   - Inside every node tooltip, effects are paired directly as **`[Trigger Pill] → [Effect Pill]`** so cause and consequence are never ambiguous.
3. **Non-Adjustable Full-Tree Overview:** The skill tree fits cleanly on the right half of the viewport in a single fixed, legible overview—no constant panning or zooming required to read your build.

---

## 2. Two-Zone Spatial Architecture

```
┌─────────────────────────────────────────┬───────────────────────────────────────────────────┐
│ LEFT PANEL: VAULT, FILTERS & BUILD      │ RIGHT PANEL: FIXED TREE OVERVIEW (NO PAN/ZOOM)    │
│                                         │                                                   │
│ ┌─────────────────────────────────────┐ │             [ Upper Wheel: Acts of Faith ]        │
│ │ Search Input  +  Active Filter Bar  │ │              ( 6 Acts + 19 Modifiers )            │
│ │ [Block ×] [Sanctification ×] [Clear]│ │                                                   │
│ └─────────────────────────────────────┘ │                     ( Root )                      │
│                                         │                                                   │
│ ┌─ Tabs ──────────────────────────────┐ │       [Left]        [Middle]        [Right]       │
│ │ Keywords | Build at a Glance | Node │ │      Ranged &         Tank &          Melee &     │
│ └─────────────────────────────────────┘ │      Reliquae         Beacon        Auto-Chastise │
│                                         │                                                   │
│ • Triggers (with node counts)           │   * Only base structural parent→child lines       │
│ • Active Effects (with node counts)     │   * NO synergy connector lines                    │
│ • Reactive Effects (with node counts)   │   * Split Outer Ring:                             │
│                                         │       Left 180° Arc  = Trigger colors             │
│ (Hover any pill → highlights tree!)     │       Right 180° Arc = Effect colors              │
└─────────────────────────────────────────┴───────────────────────────────────────────────────┘
```

### Left Side — Menu, Search, Filter Bar & Build Summary
- **Unified Filter Pill Bar:**
  - Single dedicated zone displaying active filter pills.
  - Pills can be added **either** by typing/selecting from the Search/Keyword directory **or** by **left-clicking any keyword pill inside an opened tooltip**.
  - Clicking an active filter pill (or its `×`) removes it; includes a `Clear All` control.
- **Selected Build Pills *(Unified Max-Stat + Trigger Dropdowns)*:**
  - Automatically populates **every Trigger & Effect keyword present in your currently selected nodes (`0–30`)** as color-coded pills (using the 4-finish system).
  - **Effect Pills** display the **Max Stat (`True Multiplicative Max` + `Base + Conditional`)** and node counter directly on the pill row.
  - **Expandable Dropdown per Pill:** Clicking a Build Pill expands a dropdown listing the **exact names of the selected nodes** applying/triggering it, grouped by `Always-On`, `Active Trigger`, and `Reactive Trigger`, rendered in **color-matched text**.
- **Clickable Build List *(0–30 Selected Nodes)*:**
  - Lists every node currently allocated in your build with **color-matched text** matching the node's colors.
  - **Exact Continuity with Tree Nodes:** Hovering a node name in the Build List (or inside a pill dropdown) runs the **same highlight handler** as hovering that node on the tree; **clicking** a node name opens its Tooltip on the left and activates its highlight!
- **Categorized Keyword Directory (`Active Triggers`, `Reactive Triggers`, `Active Effects`, `Reactive Effects`):**
  - Every keyword (`48` total) renders as a color-coded pill with a **live node counter** (`selected / total`).
  - **Pill Hover Behavior:** Hovering over *any* pill anywhere on the left immediately highlights all matching nodes on the tree in real time.
  - **Bidirectional Completeness:** Inspecting any Trigger lists all Effects it can produce; inspecting any Effect lists all Triggers that fire it (plus exact Patch `1.14.1` Lua code truth & bug alerts).

### Right Side — Fixed Non-Adjustable Tree Overview
- Displays all **102 nodes** (`1` Root + `25` Upper Wheel + `76` Lower Lattice) scaled cleanly to fit the right viewport pane without scrollbars or manual zoom/pan controls.
- Shows **only** the native structural parent→child connection lines (no dynamic synergy lines).
- Enforces Darktide tree rules: `30`-point cap, connected pathing from Root, max `2` Acts of Faith, and `exclusive_group` lock states.

---

## 3. Color-Coded Taxonomy (`4 Quadrants × 4 Distinct Material Finishes`)

Every keyword belongs to **one of four quadrants**, each rendered with its own unmistakable **material/lighting finish** across both UI pills and split node-ring arcs—while every individual keyword inside that quadrant carries its own unique hue:

| Quadrant | Material / Lighting Finish | Visual Character |
| :--- | :--- | :--- |
| **1. Active Triggers** *(Deliberate combat/ability actions)* | **Metallic** | Brushed specular sheen (`linear-gradient` bevels: copper, bronze, gunmetal, anodized cobalt/violet) — tactile & mechanical. |
| **2. Reactive Triggers** *(Incoming events, thresholds & ambient states)* | **Pastel Gloss** | Smooth, high-lightness translucent gloss (`rgba` glass highlight + soft pastel coral, lavender, sky, rose, mint). |
| **3. Active Effects** *(Offense, debuffs & proactive power)* | **Neon / Glow** | High-saturation electric cores with crisp outer bloom (`drop-shadow` / neon rim: holy gold, flame orange, hot crimson, arc cyan). |
| **4. Reactive Effects** *(Mitigation, healing, immunities & Faith return)* | **Sparkly / Candy Paint** | Deep saturated candy-coat gradients (`candy emerald`, `candy sapphire`, `candy amethyst`, `imperial gold`) speckled with fine metallic sparkle glints. |

### A. Active Triggers (`15` — Metallic Finish, Left Ring Arc)
`Melee Hit` *(Copper)* · `Heavy Attack` *(Burnished Bronze)* · `Melee Kill` *(Crimson Steel)* · `Ranged Hit` *(Rose Titanium)* · `Ranged Kill` *(Ruby Chrome)* · `Weakspot` *(Magenta Alloy)* · `Block` *(Teal Steel)* · `Stagger / Push` *(Brass Gold)* · `Dodge` *(Ice Chrome)* · `Sprint` *(Aqua Steel)* · `Spend Stamina` *(Mint Bronze)* · `Act of Faith` *(Anodized Indigo)* · `≥10 Faith Spent` *(Violet Brass)* · `≥15 Faith Spent` *(Imperial Chrome)* · `Double-Tag` *(Cobalt Steel)*

### B. Reactive Triggers (`8` — Pastel Gloss Finish, Left Ring Arc)
`Damage Taken` *(Pastel Coral Gloss)* · `Corruption Event` *(Pastel Chartreuse Gloss)* · `Revive / Assist` *(Pastel Sky Gloss)* · `Health Pool / Missing HP` *(Pastel Rose Gloss)* · `Faith Pool / Missing Faith` *(Pastel Lavender Gloss)* · `Target Burning / Sanctified` *(Pastel Peach-Gold Gloss)* · `Coherency` *(Pastel Mint-Aqua Gloss)* · `Always-On` *(Pearl Silver Gloss)*

### C. Active Effects (`14` — Neon / Glow Finish, Right Ring Arc)
`Sanctification` *(Neon Holy Gold)* · `Burn` *(Neon Flame Orange)* · `Bleed` *(Neon Blood Red)* · `Electrocution` *(Neon Electric Cyan)* · `Brittleness` *(Neon Acid Lime)* · `Taunt` *(Neon Hot Magenta)* · `Stagger / Suppression` *(Neon Amber)* · `Strength (Power)` *(Neon Molten Red-Gold)* · `Damage Bonus` *(Neon Ruby)* · `Attack Speed` *(Neon Volt-Cyan)* · `Rending` *(Neon Ultraviolet)* · `Cleave & Impact` *(Neon Sunburst)* · `Ammo / Reload` *(Neon Brass)* · `Move Speed / Smoke / Fire Clear` *(Neon Seafoam)*

### D. Reactive Effects (`12` — Sparkly / Candy Paint Finish, Right Ring Arc)
`All-Damage Resistance` *(Candy Sapphire Sparkle)* · `Toughness DR` *(Candy Cyan Sparkle)* · `Toughness Replenishment` *(Candy Emerald Sparkle)* · `Yellow Toughness` *(Candy Imperial Gold Sparkle)* · `Gilded Health` *(Candy Honey-Amber Sparkle)* · `Hit Cap / Faith Absorption` *(Candy Prism Sparkle)* · `Unkillable / Death Resist` *(Candy Pearl-Gold Sparkle)* · `Immunities (Stun/Suppress/Disable)` *(Candy Ice-Blue Sparkle)* · `Corruption Resist & Cleanse` *(Candy Jade-Mint Sparkle)* · `Block / Stamina / +1 Dodge` *(Candy Teal Sparkle)* · `Faith Regen / Cap / Cost` *(Candy Amethyst Sparkle)* · `Team CDR / Revive / Coherency / +1 Wound` *(Candy Rose-Gold Sparkle)*

---

## 4. Node Outer Ring & Highlight Priority Rules

### Split Outer Ring Geometry (No Connector Lines)
```
          ╭───╮
   Left   │   │   Right
  180°    │ ◈ │   180°
 Triggers │   │  Effects
          ╰───╯
```
- **Left Semicircle (`180°`):** Displays color-coded arc segments for **every Trigger** on the node (e.g., 2 triggers = two `90°` colored segments; 3 triggers = three `60°` colored segments).
- **Right Semicircle (`180°`):** Displays color-coded arc segments for **every Active & Reactive Effect** on the node (e.g., 2 effects = two `90°` colored segments).

### Strict Display & Priority Rules

| State | Outer Split Ring Visible? | Visual Behavior |
| :--- | :--- | :--- |
| **1. Node Hover *(Highest Priority)*** | **YES** (on hovered node + all synergistic Trigger/Effect partner nodes) | **Overrides and dims active Filter highlights.** Hovered node + all nodes connected via Trigger↔Effect synergy or shared bucket display their split multi-color rings brightly; unrelated nodes dim. |
| **2. Keyword Pill Hover** | **YES** (on all nodes containing the hovered keyword) | Immediately highlights every node matching that keyword pill across the tree (dimming non-matching nodes). |
| **3. Active Filter Pill(s)** | **YES** (on all nodes matching the active filter bar) | Highlights matching nodes with their full multi-color split outer rings; non-matching nodes dim softly. *(Suspended/dimmed while hovering a node.)* |
| **4. Idle *(No Hover, No Filter)*** | **NO** *(on all nodes)* | Split Trigger/Effect outer rings **only** appear when hovering or filtering. At rest, **picked** nodes show only a clean lit gold/brass inner border + active tree path; unpicked nodes stay dimmed/unlit. |

---

## 5. Confirmed Behavior & Final Interaction Detail

### Locked Rules
- **Docked Left-Side Tooltips *(Split Top Slot, Click-Only)*:**
  - **No tooltip opens on hover**—hovering stays purely for instant tree highlighting, keeping the scrolling left sidebar completely stable!
  - **Split Top Slot Placement:** When clicked open, the Tooltip docks cleanly below the Filter Bar (`~38–42%` max height with its own internal scroll if needed), while your Build Pills, Build List, and Keyword Directory remain visible and scrollable underneath. Closing (`×`, `Esc`, or clicking empty tree canvas) collapses the slot back to `0px`.
  - **Unified Node & Name Interaction:** Hovering a node on the tree **or** hovering a node name in the Build List / Pill Dropdown executes the **exact same `hoverNode` highlight**; **Left-Clicking** either a node on the tree **or** a node name in the Build List / Pill Dropdown **opens/pins its Tooltip on the left** and activates its highlight.
  - **Left-Click any keyword pill inside an opened tooltip:** Adds/toggles that pill in the Filter Pill Bar.
- **Allocating Nodes (`0–30` Build Selection):**
  - **Double-Click a node** on the tree directly adds/removes it from your build.
  - **`+ Add to Build` / `✓ In Build (Remove)` button** at the top of the opened Left Tooltip also adds/removes the node.
- **Multi-Filter Matching (`ANY` / `OR`):** When multiple filter pills are active in the Filter Bar, **all** nodes matching *any* of the active filter pills highlight on the tree with their split Trigger/Effect rings.
- **Node Hover Scope (`All Related Nodes`):** Hovering over a node (or node name) highlights the node **plus every related/synergistic Trigger↔Effect partner across the entire tree** (dimming active filter highlights while hovered).
- **Idle Ring Visibility (`Hover & Filter Only`):** At rest (no hover, no filter), **no nodes display the split Trigger/Effect outer ring**—allocated build nodes simply show a clean lit inner gold frame, while the left-side Build Summary lists all active Trigger/Effect pills with expandable node-name dropdowns.
