import type { VaultData } from '../types/vault'
import type { VaultTaxonomy } from './taxonomy'

export interface SvgMaterialDefsProps {
  vault: VaultData
  taxonomy: VaultTaxonomy
}

/**
 * Shared SVG `<defs>` library rendering the 4 distinct material finishes on tree node
 * split outer-ring arcs AND authentic Darktide node frame medallions:
 *   1. Metallic       — multi-stop specular bevel linearGradient
 *   2. Pastel Gloss   — high-lightness glass dome linearGradient
 *   3. Neon / Glow    — saturated electric core gradient + feGaussianBlur outer bloom filter
 *   4. Candy Sparkle  — deep candy-coat gradient + sparkle glint overlay pattern
 */
export function SvgMaterialDefs({ vault, taxonomy }: SvgMaterialDefsProps) {
  return (
    <defs>
      {/* Neon Glow bloom filter for Active Effects & highlighted arcs */}
      <filter id="sv-filter-neon" x="-45%" y="-45%" width="190%" height="190%">
        <feGaussianBlur in="SourceGraphic" stdDeviation="2.4" result="blur" />
        <feMerge>
          <feMergeNode in="blur" />
          <feMergeNode in="SourceGraphic" />
        </feMerge>
      </filter>

      {/* Soft gold aura filter for allocated / picked Darktide nodes */}
      <filter id="sv-filter-picked-gold" x="-40%" y="-40%" width="180%" height="180%">
        <feGaussianBlur in="SourceAlpha" stdDeviation="3.2" result="shadow" />
        <feFlood floodColor="#f2c45a" floodOpacity="0.55" result="gold" />
        <feComposite in="gold" in2="shadow" operator="in" result="glow" />
        <feMerge>
          <feMergeNode in="glow" />
          <feMergeNode in="SourceGraphic" />
        </feMerge>
      </filter>

      {/* Strong gold focus glow for selected, sidebar-hovered, or filtered nodes */}
      <filter id="sv-filter-focus-gold" x="-65%" y="-65%" width="230%" height="230%">
        <feGaussianBlur in="SourceAlpha" stdDeviation="7" result="shadow1" />
        <feFlood floodColor="#fbbf24" floodOpacity="0.95" result="gold1" />
        <feComposite in="gold1" in2="shadow1" operator="in" result="glow1" />
        <feGaussianBlur in="SourceAlpha" stdDeviation="14" result="shadow2" />
        <feFlood floodColor="#f59e0b" floodOpacity="0.65" result="gold2" />
        <feComposite in="gold2" in2="shadow2" operator="in" result="glow2" />
        <feMerge>
          <feMergeNode in="glow2" />
          <feMergeNode in="glow1" />
          <feMergeNode in="SourceGraphic" />
        </feMerge>
      </filter>

      {/* Fine metallic sparkle glint overlay pattern for Candy Sparkle arcs */}
      <pattern
        id="sv-sparkle-glints"
        width="14"
        height="14"
        patternUnits="userSpaceOnUse"
      >
        <circle cx="2.5" cy="3" r="0.7" fill="#ffffff" fillOpacity="0.85" />
        <circle cx="9.5" cy="2.2" r="0.5" fill="#fff6cc" fillOpacity="0.75" />
        <circle cx="6.2" cy="8.4" r="0.75" fill="#ffffff" fillOpacity="0.9" />
        <circle cx="12" cy="10.8" r="0.55" fill="#fff0b3" fillOpacity="0.8" />
        <circle cx="3" cy="12" r="0.45" fill="#ffffff" fillOpacity="0.65" />
      </pattern>

      {/* Authentic Darktide Node Frame Gradients (Gold Acts, Silver Root, Cyan Passives, Purple Keystones) */}
      <linearGradient id="sv-frame-gold" x1="0%" y1="0%" x2="100%" y2="100%">
        <stop offset="0%" stopColor="#fff0b8" />
        <stop offset="35%" stopColor="#d9aa43" />
        <stop offset="70%" stopColor="#8f6319" />
        <stop offset="100%" stopColor="#e4bc5a" />
      </linearGradient>

      <radialGradient id="sv-fill-gold" cx="50%" cy="38%" r="65%">
        <stop offset="0%" stopColor="#7a5818" />
        <stop offset="70%" stopColor="#3c2908" />
        <stop offset="100%" stopColor="#1b1203" />
      </radialGradient>

      <linearGradient id="sv-frame-silver" x1="0%" y1="0%" x2="100%" y2="100%">
        <stop offset="0%" stopColor="#f1f5f9" />
        <stop offset="45%" stopColor="#94a3b8" />
        <stop offset="80%" stopColor="#475569" />
        <stop offset="100%" stopColor="#cbd5e1" />
      </linearGradient>

      <radialGradient id="sv-fill-cyan" cx="50%" cy="38%" r="65%">
        <stop offset="0%" stopColor="#63d8f2" />
        <stop offset="60%" stopColor="#1d6a87" />
        <stop offset="100%" stopColor="#0c2636" />
      </radialGradient>

      <linearGradient id="sv-frame-purple" x1="0%" y1="0%" x2="100%" y2="100%">
        <stop offset="0%" stopColor="#f0d6ff" />
        <stop offset="45%" stopColor="#a855f7" />
        <stop offset="80%" stopColor="#581c87" />
        <stop offset="100%" stopColor="#d8b4fe" />
      </linearGradient>

      <radialGradient id="sv-fill-purple" cx="50%" cy="38%" r="65%">
        <stop offset="0%" stopColor="#9333ea" />
        <stop offset="65%" stopColor="#4c1d95" />
        <stop offset="100%" stopColor="#1e0a3c" />
      </radialGradient>

      {/* Blitz (`tactical` / `tactical_modifier`): Amber / Copper-Orange */}
      <linearGradient id="sv-frame-amber" x1="0%" y1="0%" x2="100%" y2="100%">
        <stop offset="0%" stopColor="#fed7aa" />
        <stop offset="40%" stopColor="#f97316" />
        <stop offset="78%" stopColor="#9a3412" />
        <stop offset="100%" stopColor="#fb923c" />
      </linearGradient>

      <radialGradient id="sv-fill-amber" cx="50%" cy="38%" r="65%">
        <stop offset="0%" stopColor="#ea580c" />
        <stop offset="65%" stopColor="#7c2d12" />
        <stop offset="100%" stopColor="#2c0f06" />
      </radialGradient>

      {/* Coherency Aura (`aura`): Emerald / Teal-Gold */}
      <linearGradient id="sv-frame-teal" x1="0%" y1="0%" x2="100%" y2="100%">
        <stop offset="0%" stopColor="#ccfbf1" />
        <stop offset="42%" stopColor="#2dd4bf" />
        <stop offset="78%" stopColor="#115e59" />
        <stop offset="100%" stopColor="#5eead4" />
      </linearGradient>

      <radialGradient id="sv-fill-teal" cx="50%" cy="38%" r="65%">
        <stop offset="0%" stopColor="#14b8a6" />
        <stop offset="65%" stopColor="#115e59" />
        <stop offset="100%" stopColor="#042f2e" />
      </radialGradient>

      {/* Minor Stat (`stat`): Compact Slate / Silver */}
      <radialGradient id="sv-fill-slate" cx="50%" cy="38%" r="65%">
        <stop offset="0%" stopColor="#64748b" />
        <stop offset="65%" stopColor="#334155" />
        <stop offset="100%" stopColor="#0f172a" />
      </radialGradient>

      {/* Per-Keyword Material Gradients (`#sv-grad-<keywordId>`) */}
      {vault.keywords.map((kw) => {
        const t = taxonomy.keywordTokens[kw.id]
        if (!t) return null
        if (t.finish === 'metallic') {
          return (
            <linearGradient
              key={kw.id}
              id={`sv-grad-${kw.id}`}
              x1="0%"
              y1="0%"
              x2="100%"
              y2="100%"
            >
              <stop offset="0%" stopColor={t.dark} />
              <stop offset="28%" stopColor={t.mid} />
              <stop offset="48%" stopColor={t.light} />
              <stop offset="56%" stopColor="#ffffff" stopOpacity="0.92" />
              <stop offset="72%" stopColor={t.mid} />
              <stop offset="100%" stopColor={t.dark} />
            </linearGradient>
          )
        }

        if (t.finish === 'pastel_gloss') {
          return (
            <linearGradient
              key={kw.id}
              id={`sv-grad-${kw.id}`}
              x1="0%"
              y1="0%"
              x2="0%"
              y2="100%"
            >
              <stop offset="0%" stopColor="#ffffff" />
              <stop offset="32%" stopColor={t.light} />
              <stop offset="75%" stopColor={t.mid} />
              <stop offset="100%" stopColor={t.hex} />
            </linearGradient>
          )
        }

        if (t.finish === 'neon_glow') {
          return (
            <linearGradient
              key={kw.id}
              id={`sv-grad-${kw.id}`}
              x1="0%"
              y1="0%"
              x2="100%"
              y2="100%"
            >
              <stop offset="0%" stopColor={t.light} />
              <stop offset="50%" stopColor={t.hex} />
              <stop offset="100%" stopColor={t.light} />
            </linearGradient>
          )
        }

        // candy_sparkle
        return (
          <linearGradient
            key={kw.id}
            id={`sv-grad-${kw.id}`}
            x1="0%"
            y1="0%"
            x2="100%"
            y2="100%"
          >
            <stop offset="0%" stopColor={t.light} />
            <stop offset="48%" stopColor={t.mid} />
            <stop offset="100%" stopColor={t.dark} />
          </linearGradient>
        )
      })}
    </defs>
  )
}
