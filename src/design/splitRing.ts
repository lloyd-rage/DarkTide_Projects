import type { NodeType, VaultData, VaultNode } from '../types/vault'
import { DAUNTLESS_TAXONOMY, type VaultTaxonomy } from './taxonomy'

/**
 * Unscaled base frame radius & split outer-ring radius in native Darktide tree coordinates.
 * Covers all 12 Darktide `NodeType` variants across all 8 classes:
 *   - `'ability_choice'` (Sisters Acts of Faith on wide Upper Wheel) uses full `44 / 58`
 *   - `'ability'` (standard Combat Abilities inline at `97.5` spacing) uses `39 / 49.5` so adjacent
 *     `ability <-> ability_modifier` outer split rings never collide at `1.0x` tree scale.
 */
export function getBaseNodeRadii(type: NodeType): {
  bodyR: number
  ringR: number
  ringStroke: number
} {
  switch (type) {
    case 'start':
      return { bodyR: 46, ringR: 56, ringStroke: 6 }
    case 'ability_choice':
      return { bodyR: 44, ringR: 58, ringStroke: 6.5 }
    case 'ability':
      return { bodyR: 39, ringR: 49.5, ringStroke: 6 }
    case 'tactical':
      return { bodyR: 38, ringR: 49, ringStroke: 6 }
    case 'aura':
      return { bodyR: 38, ringR: 49, ringStroke: 6 }
    case 'keystone':
      return { bodyR: 40, ringR: 51, ringStroke: 6.5 }
    case 'stat':
      return { bodyR: 23, ringR: 32.5, ringStroke: 4.8 }
    case 'ability_modifier':
    case 'ability_choice_modifier':
    case 'tactical_modifier':
    case 'keystone_modifier':
    case 'default':
    default:
      return { bodyR: 28, ringR: 38.5, ringStroke: 5.4 }
  }
}

/**
 * Computes a uniform `< 1` medallion/ring scale factor ONLY when a class tree places nodes tighter
 * than the unscaled outer split-ring backing clearance (e.g. Hive Scum `broker_tree.lua` where
 * `keystone <-> default/keystone_modifier` spacing is `76.5` units). Returns `1` for all standard-spaced trees.
 */
export function computeTreeRadiusScale(vault: VaultData): number {
  let scale = 1
  const nodes = vault.nodes
  const CLEARANCE = 0.8
  for (let i = 0; i < nodes.length; i++) {
    const a = nodes[i]
    const ra = getBaseNodeRadii(a.type)
    const outerA = ra.ringR + (ra.ringStroke + 3) / 2
    for (let j = i + 1; j < nodes.length; j++) {
      const b = nodes[j]
      const dist = Math.hypot(a.x - b.x, a.y - b.y)
      if (dist < 1) continue
      const rb = getBaseNodeRadii(b.type)
      const outerB = rb.ringR + (rb.ringStroke + 3) / 2
      const needed = outerA + outerB
      if (dist - CLEARANCE < needed * scale) {
        scale = Math.max(0.65, (dist - CLEARANCE) / needed)
      }
    }
  }
  return scale
}

export function getNodeRadii(
  node: Pick<VaultNode, 'type'>,
  treeScale = 1,
): { bodyR: number; ringR: number; ringStroke: number } {
  const base = getBaseNodeRadii(node.type)
  if (treeScale === 1) return base
  return {
    bodyR: base.bodyR * treeScale,
    ringR: base.ringR * treeScale,
    ringStroke: base.ringStroke * treeScale,
  }
}

export interface ArcSegmentSpec {
  keywordId: string
  d: string
  paint: string
  hex: string
  isNeon: boolean
  isSparkle: boolean
}

function polarToCartesian(cx: number, cy: number, r: number, angleDeg: number) {
  const rad = ((angleDeg - 90) * Math.PI) / 180
  return {
    x: cx + r * Math.cos(rad),
    y: cy + r * Math.sin(rad),
  }
}

/**
 * Generates an SVG arc path centered at `(cx, cy)` with radius `r` from `startDeg` to `endDeg`
 * where `0°` = 12 o'clock, `90°` = 3 o'clock, `180°` = 6 o'clock, `270°` = 9 o'clock.
 */
export function describeArc(
  cx: number,
  cy: number,
  r: number,
  startDeg: number,
  endDeg: number,
): string {
  const start = polarToCartesian(cx, cy, r, startDeg)
  const end = polarToCartesian(cx, cy, r, endDeg)
  const sweep = endDeg - startDeg
  const largeArcFlag = sweep > 180 ? 1 : 0
  return `M ${start.x.toFixed(2)} ${start.y.toFixed(2)} A ${r} ${r} 0 ${largeArcFlag} 1 ${end.x.toFixed(2)} ${end.y.toFixed(2)}`
}

/**
 * Computes the Left-180° Trigger arc segments (`180° -> 360°`) and
 * Right-180° Effect arc segments (`0° -> 180°`) for a node's split outer ring
 * (UX_UI_SSOT §4: "Left 180° = Trigger colors, Right 180° = Effect colors").
 */
export function buildSplitRingSegments(
  cx: number,
  cy: number,
  radius: number,
  triggerIds: string[],
  effectIds: string[],
  gapDeg = 4,
  taxonomy: VaultTaxonomy = DAUNTLESS_TAXONOMY,
): { leftTriggers: ArcSegmentSpec[]; rightEffects: ArcSegmentSpec[] } {
  const makeSide = (ids: string[], sideStart: number, sideEnd: number): ArcSegmentSpec[] => {
    if (ids.length === 0) return []
    const span = sideEnd - sideStart
    const step = span / ids.length
    const pad = ids.length === 1 ? gapDeg * 0.75 : gapDeg * 0.5

    return ids.map((id, index) => {
      const a0 = sideStart + index * step + pad
      const a1 = sideStart + (index + 1) * step - pad
      const tok = taxonomy.keywordTokens[id]
      return {
        keywordId: id,
        d: describeArc(cx, cy, radius, a0, Math.max(a0 + 2, a1)),
        paint: tok ? tok.svgPaint : '#94a3b8',
        hex: tok ? tok.hex : '#94a3b8',
        isNeon: tok?.finish === 'neon_glow',
        isSparkle: tok?.finish === 'candy_sparkle',
      }
    })
  }

  return {
    leftTriggers: makeSide(triggerIds, 182, 358),
    rightEffects: makeSide(effectIds, 2, 178),
  }
}
