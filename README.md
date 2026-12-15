# Sanctuary Vault — Darktide 8-Class Build & Mechanics Planner

**Live Tool:** [https://lloyd-rage.github.io/DarkTide_Projects/](https://lloyd-rage.github.io/DarkTide_Projects/)

**Sanctuary Vault** is a fast, ad-free skill-tree builder and mechanics breakdown tool for **Warhammer 40,000: Darktide** (Patch `1.14.1`), covering **all 8 playable classes** (`696` talent nodes and `24` starter builds).

Instead of just copying in-game descriptions, every talent in Sanctuary Vault is audited against Darktide's decompiled Lua game scripts so you can see **what your build actually does in-engine**.

---

## What It Does (Simple Breakdown)

- **All 8 Darktide Classes:** Sisters Novitiate, Veteran, Zealot, Psyker, Ogryn, Arbites, Hive Scum, and Skitarii (including Skitarii's center-out radial Cog-Wheel tree).
- **Full 30-Point Skill Tree Builder:** Enforces Darktide's real pathing rules, point thresholds, mutually exclusive choices, Sisters `F`/`G` Act-of-Faith slots, and incompatible talents (such as Arbites *Lone Wolf* locking Cyber-Mastiff nodes).
- **Color-Coded `[Trigger] → [Effect]` Pills:** Breaks every talent down into simple **`[When X Happens] → [You Get Y]`** tags so synergies jump off the screen without reading walls of text.
- **Live Build Summary ("Build at a Glance"):** Automatically totals your build's stats and groups every picked talent by what activates it (*Always-On*, *On Melee Kill*, *On Dodge*, *On Crit*, *On Combat Ability*, etc.).
- **24 Ready-to-Play Presets & One-Click URL Sharing:** Includes `3` verified `30/30` builds per class. Every change updates a compact `#build=...` link you can bookmark or send to friends—no account or login required.

---

## How It's Different from GamesLantern & Other Build Tools

Sites like **GamesLantern** are great community hubs for browsing player-submitted guides, weapon loadouts, and blessings. **Sanctuary Vault** focuses specifically on **talent-tree mechanics, synergy discovery, and real engine math**:

| Feature | Standard Build Tools (e.g. GamesLantern) | Sanctuary Vault |
| :--- | :--- | :--- |
| **Source of Truth** | Displays standard in-game tooltip text | Audited against **decompiled Patch `1.14.1` Lua code** (`buff_templates` & `talent_settings`) |
| **Hidden Mechanics & Bugs** | Unlisted unless a user writes a guide note | **174 built-in engine alerts** (`BUG`, `HIDDEN`, `NOTE`) flagging broken talents, secret internal cooldowns, and misleading tooltips |
| **Finding Synergies** | Read node descriptions one by one | **Interactive `[Trigger] → [Effect]` pills** — hover or filter any mechanic (Bleed, Soulblaze, Chem Toxin, Rending, Dodge, Crit) to light up every connected node on the tree |
| **Stat & DR Totals** | No stat totals (or simple flat addition) | **True Darktide math:** multiplicative `1 − Π(1 − x)` All-DR & Toughness DR, separated into **Always-On Base** vs. **Conditional Proc** ceilings |
| **Action Breakdown** | Static list of selected talent icons | **Grouped by combat trigger** — see everything that fires *On Melee Hit*, *On Weakspot*, *On Stimm Use*, or *On Toughness Break* in one view |
| **Speed & Privacy** | Multi-page site with ads, accounts & trackers | **Instant static web app** — zero ads, zero login walls, mobile-friendly zoom/pan, and buildable as a single offline `.html` file |

### Examples of What Lua Auditing Catches
- **Misleading attack restrictions:** Talents whose English tooltip says *"Critical Strikes..."* or *"On Taking Damage..."*, while the Lua code silently restricts them to **Melee Crits only** or **Health damage only**.
- **Broken formulas & typos:** Talents where a developer typo (like `.cooldown` instead of `.cooldown_duration`, or halving an execute threshold twice) completely changes how the node performs in live matches.
- **Hidden team interactions:** Passives that secretly trigger off **any teammate's** status effects (Soulblaze / Chem Toxin) or auras that apply **map-wide** regardless of Coherency range.

---

## Included Classes

| Class | Internal ID | Nodes | Tree Layout | Starter `30/30` Presets |
| :--- | :--- | :---: | :--- | :---: |
| **Sisters Novitiate** | `dauntless` | 102 | Upper Wheel + 3 Branches | 3 |
| **Veteran** | `veteran` | 77 | 3 Vertical Branches | 3 |
| **Zealot** | `zealot` | 83 | 3 Vertical Branches | 3 |
| **Psyker** | `psyker` | 82 | 3 Vertical Branches | 3 |
| **Ogryn** | `ogryn` | 87 | 3 Vertical Branches | 3 |
| **Arbites** | `adamant` | 87 | 3 Vertical Branches | 3 |
| **Hive Scum** | `broker` | 80 | 3 Vertical Branches | 3 |
| **Skitarii** | `cryptic` | 98 | Radial Center-Out Cog-Wheel | 3 |

---

## Local Development

```bash
npm install
npm run dev
```

### Production & Offline Single-File Builds

```bash
npm run build            # Code-split production bundle in dist/
npm run build:singlefile # Standalone offline HTML file in dist-single/index.html
```
