import { KEYWORD_TOKENS } from './taxonomy'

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
): { leftTriggers: ArcSegmentSpec[]; rightEffects: ArcSegmentSpec[] } {
  const makeSide = (ids: string[], sideStart: number, sideEnd: number): ArcSegmentSpec[] => {
    if (ids.length === 0) return []
    const span = sideEnd - sideStart
    const step = span / ids.length
    const pad = ids.length === 1 ? gapDeg * 0.75 : gapDeg * 0.5

    return ids.map((id, index) => {
      const a0 = sideStart + index * step + pad
      const a1 = sideStart + (index + 1) * step - pad
      const tok = KEYWORD_TOKENS[id]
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
