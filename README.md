# Sanctuary Vault · Sisters Novitiate Skill Tree & Synergy Vault

**Live App:** [https://lloyd-rage.github.io/DarkTide_Projects/](https://lloyd-rage.github.io/DarkTide_Projects/)

Zero-backend interactive **Sisters Novitiate (`dauntless`)** skill tree planner and code-verified Patch `1.14.1` synergy vault for *Warhammer 40,000: Darktide*.

## Highlights

- **102-Node Fixed Full-Tree Overview:** Native Darktide coordinates, authentic node medallions (Gold Acts of Faith, Silver Root, Cyan/Silver Passives, Purple Keystones), `30`-point budget, mutual-exclusion locks, and live `SLOT F` / `SLOT G` Act-of-Faith bindings—with zero spiderweb clutter.
- **4 Quadrants × 4 Material Finishes:**
  - **Active Triggers** *(Metallic — Left 180° Ring Arc)*
  - **Reactive Triggers** *(Pastel Gloss — Left 180° Ring Arc)*
  - **Active Effects** *(Neon Glow — Right 180° Ring Arc)*
  - **Reactive Effects** *(Sparkly Candy Paint — Right 180° Ring Arc)*
- **Bidirectional `[Trigger] → [Effect]` Tooltips & Patch `1.14.1` Lua Truth:** Every node documents exact decompiled Lua formulas, hidden code buffs (e.g., *Expert Duellist* `+5%` Toughness on every block), and confirmed bugs (e.g., *Shield of Aversion* rear blind spot, *Pious Mantra* shrinking *Auto-Chastise* HP absorption).
- **Live Multiplicative Max-Stat Engine & `#build=...` URL Sharing:** Instant `1 − Π(1 − x)` Stage-1 All-DR and Stage-2 Toughness DR totals, grouped node dropdowns, 3 verified `30/30` presets (*The Sanctuary Anchor*, *Beacon Bulwark*, *Penitent Juggernaut*), and instant `#build=<base64url>` link sharing.

## Local Development

```bash
npm install
npm run dev
```

## Production Build

```bash
npm run build
```
