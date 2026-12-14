import type { CSSProperties } from 'react'
import {
  VAULT,
  type KeywordDefinition,
  type MaterialFinish,
  type QuadrantId,
  type VaultData,
  type VaultNode,
} from '../types/vault'

export interface KeywordVisualTokens {
  id: string
  hex: string
  light: string
  mid: string
  dark: string
  text: string
  listText: string
  glow: string
  finish: MaterialFinish
  quadrant: QuadrantId
  /** SVG paint reference (`url(#sv-grad-<id>)`) for split outer-ring arcs */
  svgPaint: string
  /** Optional SVG filter reference (`url(#sv-filter-<finish>)`) */
  svgFilter?: string
  /** Inline CSS variables consumed by `.sv-pill` + `.sv-finish-*` */
  pillVars: CSSProperties
}

function parseHex(hex: string): [number, number, number] {
  const clean = hex.replace('#', '')
  const num = parseInt(clean, 16)
  return [(num >> 16) & 255, (num >> 8) & 255, num & 255]
}

function toHex(r: number, g: number, b: number): string {
  const clamp = (n: number) => Math.max(0, Math.min(255, Math.round(n)))
  return (
    '#' +
    [clamp(r), clamp(g), clamp(b)]
      .map((v) => v.toString(16).padStart(2, '0'))
      .join('')
  )
}

function mix(hexA: string, hexB: string, weightB: number): string {
  const [r1, g1, b1] = parseHex(hexA)
  const [r2, g2, b2] = parseHex(hexB)
  const w = Math.max(0, Math.min(1, weightB))
  return toHex(r1 * (1 - w) + r2 * w, g1 * (1 - w) + g2 * w, b1 * (1 - w) + b2 * w)
}

function rgba(hex: string, alpha: number): string {
  const [r, g, b] = parseHex(hex)
  return `rgba(${r}, ${g}, ${b}, ${alpha})`
}

function relativeLuminance(hex: string): number {
  const [r, g, b] = parseHex(hex).map((c) => {
    const s = c / 255
    return s <= 0.03928 ? s / 12.92 : Math.pow((s + 0.055) / 1.055, 2.4)
  })
  return 0.2126 * r + 0.7152 * g + 0.0722 * b
}

function buildVisualTokens(kw: KeywordDefinition): KeywordVisualTokens {
  const { id, hex, finish, quadrant } = kw
  let light = mix(hex, '#ffffff', 0.35)
  let mid = hex
  let dark = mix(hex, '#06080e', 0.5)
  let text = '#f8fafc'
  let glow = rgba(hex, 0.45)

  switch (finish) {
    case 'metallic': {
      light = mix(hex, '#ffffff', 0.44)
      mid = mix(hex, '#1e2430', 0.18)
      dark = mix(hex, '#07090e', 0.62)
      text = relativeLuminance(mid) > 0.44 ? '#0b101b' : '#f8fafc'
      glow = rgba(hex, 0.35)
      break
    }
    case 'pastel_gloss': {
      light = mix(hex, '#ffffff', 0.46)
      mid = mix(hex, '#ffffff', 0.12)
      dark = mix(hex, '#1e293b', 0.28)
      // Pastel gloss pills have high-lightness glass fill -> dark ink for crisp contrast
      text = '#0f172a'
      glow = rgba(hex, 0.38)
      break
    }
    case 'neon_glow': {
      light = mix(hex, '#ffffff', 0.5)
      mid = hex
      dark = mix(hex, '#05070c', 0.75)
      text = mix(hex, '#ffffff', 0.52)
      glow = rgba(hex, 0.52)
      break
    }
    case 'candy_sparkle': {
      light = mix(hex, '#ffffff', 0.38)
      mid = hex
      dark = mix(hex, '#05070f', 0.56)
      text = relativeLuminance(mid) > 0.48 ? '#0f172a' : '#ffffff'
      glow = rgba(hex, 0.46)
      break
    }
  }

  // Readable color-matched label tint on dark slate panels (Build List & Pill Dropdowns)
  const listText =
    relativeLuminance(hex) < 0.18 ? mix(hex, '#ffffff', 0.48) : mix(hex, '#ffffff', 0.2)

  const [r, g, b] = parseHex(hex)

  const pillVars = {
    '--kw-hex': hex,
    '--kw-rgb': `${r}, ${g}, ${b}`,
    '--kw-light': light,
    '--kw-mid': mid,
    '--kw-dark': dark,
    '--kw-text': text,
    '--kw-glow': glow,
  } as CSSProperties

  return {
    id,
    hex,
    light,
    mid,
    dark,
    text,
    listText,
    glow,
    finish,
    quadrant,
    svgPaint: `url(#sv-grad-${id})`,
    svgFilter: finish === 'neon_glow' ? 'url(#sv-filter-neon)' : undefined,
    pillVars,
  }
}

export const QUADRANT_ORDER: QuadrantId[] = [
  'active_trigger',
  'reactive_trigger',
  'active_effect',
  'reactive_effect',
]

export const FINISH_BADGE_LABELS: Record<MaterialFinish, string> = {
  metallic: 'CRT Rails · Left Arc',
  pastel_gloss: 'Plasma Caps · Left Arc',
  neon_glow: 'Auspex Reticle · Right Arc',
  candy_sparkle: 'Radar Lock · Right Arc',
}

export interface VaultTaxonomy {
  keywordById: Record<string, KeywordDefinition>
  keywordTokens: Record<string, KeywordVisualTokens>
  keywordsByQuadrant: Record<QuadrantId, KeywordDefinition[]>
  nodeById: Record<number, VaultNode>
}

export function buildVaultTaxonomy(vault: VaultData): VaultTaxonomy {
  const keywordById: Record<string, KeywordDefinition> = Object.fromEntries(
    vault.keywords.map((kw) => [kw.id, kw]),
  )

  const keywordTokens: Record<string, KeywordVisualTokens> = Object.fromEntries(
    vault.keywords.map((kw) => [kw.id, buildVisualTokens(kw)]),
  )

  const keywordsByQuadrant: Record<QuadrantId, KeywordDefinition[]> = {
    active_trigger: vault.keywords.filter((k) => k.quadrant === 'active_trigger'),
    reactive_trigger: vault.keywords.filter((k) => k.quadrant === 'reactive_trigger'),
    active_effect: vault.keywords.filter((k) => k.quadrant === 'active_effect'),
    reactive_effect: vault.keywords.filter((k) => k.quadrant === 'reactive_effect'),
  }

  const nodeById: Record<number, VaultNode> = Object.fromEntries(
    vault.nodes.map((n) => [n.id, n]),
  )

  return {
    keywordById,
    keywordTokens,
    keywordsByQuadrant,
    nodeById,
  }
}

export const DAUNTLESS_TAXONOMY: VaultTaxonomy = buildVaultTaxonomy(VAULT)

/** Legacy Phase 0A default-class re-exports (migrated to `VaultTaxonomy` in Phase 0B) */
export const KEYWORD_BY_ID: Record<string, KeywordDefinition> = DAUNTLESS_TAXONOMY.keywordById
export const KEYWORD_TOKENS: Record<string, KeywordVisualTokens> = DAUNTLESS_TAXONOMY.keywordTokens
export const KEYWORDS_BY_QUADRANT: Record<QuadrantId, KeywordDefinition[]> =
  DAUNTLESS_TAXONOMY.keywordsByQuadrant
export const NODE_BY_ID: Record<number, VaultNode> = DAUNTLESS_TAXONOMY.nodeById

/**
 * Color-matched text color for a node name in the Build List or Pill Dropdown
 * (UX_UI_SSOT §2: "rendered in color-matched text matching the node's colors").
 * Prefers the node's primary Effect token, falling back to its primary Trigger, or gold.
 */
export function getNodeAccentColor(
  node: VaultNode,
  taxonomy: VaultTaxonomy = DAUNTLESS_TAXONOMY,
): string {
  const primaryEffect = node.effects[0]
  if (primaryEffect && taxonomy.keywordTokens[primaryEffect]) {
    return taxonomy.keywordTokens[primaryEffect].listText
  }
  const primaryTrigger = node.triggers[0]
  if (primaryTrigger && taxonomy.keywordTokens[primaryTrigger]) {
    return taxonomy.keywordTokens[primaryTrigger].listText
  }
  return '#e5c16c'
}
