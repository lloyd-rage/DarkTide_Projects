import {
  useCallback,
  useMemo,
  useRef,
  useState,
  type MouseEvent,
  type PointerEvent,
  type WheelEvent,
} from 'react'
import { SvgMaterialDefs } from '../design/SvgMaterialDefs'
import {
  buildSplitRingSegments,
  computeTreeRadiusScale,
  getNodeRadii,
} from '../design/splitRing'
import type { VaultTaxonomy } from '../design/taxonomy'
import {
  ROOT_NODE_ID,
  getNodeSynergyPartners,
  type NodeEvaluation,
} from '../engine/treeRules'
import {
  DAUNTLESS_DEFAULT_BRANCH_LABELS,
  type ClassId,
  type VaultData,
  type VaultNode,
} from '../types/vault'

export interface SkillTreeSvgProps {
  vault: VaultData
  taxonomy: VaultTaxonomy
  pickedSet: ReadonlySet<number>
  evaluations: Record<number, NodeEvaluation>
  selectedNodeId: number | null
  hoveredNodeId: number | null
  hoveredKeywordId: string | null
  activeFilters: readonly string[]
  onHoverNode: (nodeId: number | null) => void
  onSelectNode: (nodeId: number | null) => void
  onToggleAllocateNode: (nodeId: number) => void
}

/**
 * Crisp engraved vector glyph inside each medallion so every node type & mechanic is visually distinct
 * at full-tree scale without external texture dependencies.
 */
function renderNodeGlyph(node: VaultNode, color: string, archetype: ClassId) {
  const { x, y, type, id, effects, triggers } = node

  if (type === 'start') {
    // Imperial Sunburst / Class Root Crest
    return (
      <g stroke={color} fill="none" strokeWidth="2.4" strokeLinecap="round" strokeLinejoin="round">
        <circle cx={x} cy={y} r={14} strokeOpacity="0.6" />
        <path d={`M ${x} ${y - 20} L ${x + 5} ${y - 4} L ${x + 19} ${y} L ${x + 5} ${y + 4} L ${x} ${y + 20} L ${x - 5} ${y + 4} L ${x - 19} ${y} L ${x - 5} ${y - 4} Z`} fill={color} fillOpacity="0.28" />
        <circle cx={x} cy={y} r={4.5} fill={color} />
      </g>
    )
  }

  // Dedicated glyphs for Sisters Novitiate's 6 Acts of Faith (`dauntless` only)
  if (archetype === 'dauntless' && type === 'ability_choice') {
    if (id === 1) {
      // Neural Whip: coiled lightning lash
      return (
        <path
          d={`M ${x - 13} ${y + 13} Q ${x - 16} ${y - 12} ${x + 4} ${y - 10} T ${x + 14} ${y + 8} M ${x + 8} ${y - 15} L ${x + 15} ${y - 7}`}
          fill="none"
          stroke={color}
          strokeWidth="3.2"
          strokeLinecap="round"
        />
      )
    }
    if (id === 2) {
      // Auto-Broadcaster: vox-caster dish + sound waves
      return (
        <g fill="none" stroke={color} strokeWidth="2.8" strokeLinecap="round">
          <rect x={x - 10} y={y - 8} width={11} height={16} rx={2} fill={color} fillOpacity="0.25" />
          <path d={`M ${x + 6} ${y - 8} A 10 10 0 0 1 ${x + 6} ${y + 8}`} />
          <path d={`M ${x + 11} ${y - 13} A 16 16 0 0 1 ${x + 11} ${y + 13}`} />
        </g>
      )
    }
    if (id === 3) {
      // Shield of Aversion: holyward heater shield
      return (
        <g stroke={color} strokeWidth="2.8" fill={color} fillOpacity="0.22">
          <path d={`M ${x} ${y - 16} L ${x + 14} ${y - 10} V ${y + 2} C ${x + 14} ${y + 10} ${x + 6} ${y + 16} ${x} ${y + 19} C ${x - 6} ${y + 16} ${x - 14} ${y + 10} ${x - 14} ${y + 2} V ${y - 10} Z`} />
          <path d={`M ${x} ${y - 9} V ${y + 10} M ${x - 7} ${y - 1} H ${x + 7}`} fill="none" />
        </g>
      )
    }
    if (id === 4) {
      // Icon of Purity: imperial reliquary standard / banner
      return (
        <g stroke={color} strokeWidth="2.8" strokeLinecap="round" fill="none">
          <path d={`M ${x} ${y - 18} V ${y + 18}`} />
          <path d={`M ${x - 12} ${y - 12} H ${x + 12}`} />
          <circle cx={x} cy={y - 12} r={5} fill={color} fillOpacity="0.35" />
          <path d={`M ${x - 9} ${y - 12} V ${y + 5} L ${x} ${y + 1} L ${x + 9} ${y + 5} V ${y - 12}`} fill={color} fillOpacity="0.2" />
        </g>
      )
    }
    if (id === 5) {
      // Sanctification Grenade: holy censer / orb grenade
      return (
        <g stroke={color} strokeWidth="2.8" fill={color} fillOpacity="0.22">
          <circle cx={x} cy={y + 3} r={12} />
          <path d={`M ${x - 5} ${y - 9} H ${x + 5} M ${x} ${y - 16} V ${y - 9}`} fill="none" />
          <path d={`M ${x} ${y - 3} V ${y + 9} M ${x - 6} ${y + 3} H ${x + 6}`} fill="none" />
        </g>
      )
    }
    if (id === 6) {
      // Chirurgeon's Tools: medical injector + cross
      return (
        <g stroke={color} strokeWidth="2.8" strokeLinecap="round" fill="none">
          <path d={`M ${x - 11} ${y + 11} L ${x + 9} ${y - 9}`} strokeWidth="4" />
          <path d={`M ${x + 5} ${y - 13} L ${x + 13} ${y - 5} M ${x - 15} ${y + 15} L ${x - 10} ${y + 10}`} />
          <path d={`M ${x - 11} ${y - 9} V ${y - 1} M ${x - 15} ${y - 5} H ${x - 7}`} />
        </g>
      )
    }
  }

  // Generic Combat Ability (`ability` or non-Sisters `ability_choice`): Imperial Combat Starburst
  if (type === 'ability' || type === 'ability_choice') {
    return (
      <g stroke={color} strokeWidth="2.6" fill={color} fillOpacity="0.25" strokeLinejoin="round">
        <polygon
          points={`${x},${y - 18} ${x + 5},${y - 5} ${x + 18},${y - 5} ${x + 7},${y + 4} ${x + 11},${y + 17} ${x},${y + 9} ${x - 11},${y + 17} ${x - 7},${y + 4} ${x - 18},${y - 5} ${x - 5},${y - 5}`}
        />
        <circle cx={x} cy={y} r={3.5} fill={color} />
      </g>
    )
  }

  // Blitz (`tactical`): Lightning / Grenade Burst
  if (type === 'tactical') {
    return (
      <g stroke={color} strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round">
        <path
          d={`M ${x + 3} ${y - 16} L ${x - 10} ${y + 1} H ${x - 1} L ${x - 4} ${y + 16} L ${x + 11} ${y - 2} H ${x + 2} Z`}
          fill={color}
          fillOpacity="0.28"
        />
      </g>
    )
  }

  // Coherency Aura (`aura`): Concentric Coherency Halo Crest
  if (type === 'aura') {
    return (
      <g stroke={color} strokeWidth="2.3" fill="none" strokeLinecap="round">
        <circle cx={x} cy={y} r={14} strokeDasharray="5 3" strokeOpacity="0.85" />
        <circle cx={x} cy={y} r={7.5} fill={color} fillOpacity="0.24" />
        <circle cx={x} cy={y} r={2.6} fill={color} />
        <path d={`M ${x} ${y - 18} V ${y - 13} M ${x} ${y + 13} V ${y + 18} M ${x - 18} ${y} H ${x - 13} M ${x + 13} ${y} H ${x + 18}`} />
      </g>
    )
  }

  if (type === 'keystone') {
    // Ornate 4-point Imperial keystone diamond sigil
    return (
      <g stroke={color} strokeWidth="2.6" fill={color} fillOpacity="0.26" strokeLinejoin="round">
        <polygon points={`${x},${y - 17} ${x + 6},${y - 6} ${x + 17},${y} ${x + 6},${y + 6} ${x},${y + 17} ${x - 6},${y + 6} ${x - 17},${y} ${x - 6},${y - 6}`} />
        <circle cx={x} cy={y} r={4.5} fill={color} />
      </g>
    )
  }

  // Compact Minor Stat (`stat`): Crisp plus / chevron pip
  if (type === 'stat') {
    return (
      <g stroke={color} strokeWidth="2.4" strokeLinecap="round" strokeLinejoin="round" fill="none">
        <path d={`M ${x} ${y - 7} V ${y + 7} M ${x - 7} ${y} H ${x + 7}`} />
      </g>
    )
  }

  // Compact engraved glyph based on primary mechanic for passives & modifiers
  const eff = effects[0] ?? ''
  const trig = triggers[0] ?? ''

  if (eff === 'all_dr' || eff === 'tdr' || trig === 'block') {
    // Shield glyph
    return (
      <path
        d={`M ${x} ${y - 11} L ${x + 9} ${y - 7} V ${y + 1} C ${x + 9} ${y + 6} ${x + 4} ${y + 10} ${x} ${y + 12} C ${x - 4} ${y + 10} ${x - 9} ${y + 6} ${x - 9} ${y + 1} V ${y - 7} Z`}
        fill={color}
        fillOpacity="0.25"
        stroke={color}
        strokeWidth="2.1"
      />
    )
  }

  if (eff === 'sanctification' || eff === 'burn') {
    // Holy flame / sunburst
    return (
      <g stroke={color} strokeWidth="2.1" fill={color} fillOpacity="0.28">
        <path d={`M ${x} ${y - 12} C ${x + 7} ${y - 4} ${x + 9} ${y + 3} ${x} ${y + 11} C ${x - 9} ${y + 3} ${x - 7} ${y - 4} ${x} ${y - 12} Z`} />
      </g>
    )
  }

  if (eff === 'toughness_replenish' || eff === 'yellow_toughness' || eff === 'gilded_health' || eff === 'unkillable') {
    // Plus / restoration cross
    return (
      <path
        d={`M ${x} ${y - 10} V ${y + 10} M ${x - 10} ${y} H ${x + 10}`}
        stroke={color}
        strokeWidth="3"
        strokeLinecap="round"
      />
    )
  }

  if (eff === 'faith_economy') {
    // Diamond chalice / Faith spark
    return (
      <polygon
        points={`${x},${y - 11} ${x + 8},${y} ${x},${y + 11} ${x - 8},${y}`}
        fill={color}
        fillOpacity="0.28"
        stroke={color}
        strokeWidth="2.1"
      />
    )
  }

  if (trig === 'ranged_hit' || trig === 'ranged_kill' || trig === 'weakspot' || eff === 'ammo_reload') {
    // Crosshair / reticle
    return (
      <g stroke={color} strokeWidth="2" fill="none">
        <circle cx={x} cy={y} r={8} />
        <path d={`M ${x} ${y - 12} V ${y - 5} M ${x} ${y + 5} V ${y + 12} M ${x - 12} ${y} H ${x - 5} M ${x + 5} ${y} H ${x + 12}`} />
      </g>
    )
  }

  // Default melee / offensive blade chevron
  return (
    <g stroke={color} strokeWidth="2.2" strokeLinecap="round" strokeLinejoin="round" fill="none">
      <path d={`M ${x - 8} ${y + 8} L ${x + 8} ${y - 8}`} />
      <path d={`M ${x - 7} ${y + 1} L ${x - 1} ${y + 7}`} />
      <circle cx={x + 8} cy={y - 8} r={1.8} fill={color} />
    </g>
  )
}

/**
 * Renders the authentic Darktide frame geometry per node type across all 12 Darktide `NodeType`s:
 *   - Combat Abilities / Acts of Faith (`ability`, `ability_choice`): Large Gold 4-lobed quatrefoil + F/G badge when applicable
 *   - Ability Modifiers (`ability_modifier`, `ability_choice_modifier`): Compact Gold four-petal modifier frame
 *   - Blitz (`tactical`, `tactical_modifier`): Amber/Copper-Orange frame
 *   - Coherency Aura (`aura`): Teal/Emerald-Gold double-ring frame
 *   - Root (`start`): Ornate Silver medallion
 *   - Passives (`default`): Cyan medallion inside ornate Silver ring
 *   - Minor Stats (`stat`): Compact Silver/Slate medallion
 *   - Keystones (`keystone`, `keystone_modifier`): Large / Medium Purple medallions
 */
function renderScaledNodeGlyph(
  node: VaultNode,
  color: string,
  archetype: ClassId,
  glyphScale: number,
) {
  const glyph = renderNodeGlyph(node, color, archetype)
  if (Math.abs(glyphScale - 1) < 0.001) return glyph
  const { x, y } = node
  return (
    <g transform={`translate(${x}, ${y}) scale(${glyphScale}) translate(${-x}, ${-y})`}>
      {glyph}
    </g>
  )
}

function renderDarktideMedallion(
  node: VaultNode,
  ev: NodeEvaluation,
  isSelected: boolean,
  archetype: ClassId,
  treeScale = 1,
) {
  const { x, y, type } = node
  const { bodyR } = getNodeRadii(node, treeScale)
  const allocated = ev.allocated
  const available = ev.canAllocate
  const locked = ev.lockedByExclusive

  const pickedGoldFilter = allocated && type !== 'start' ? 'url(#sv-filter-picked-gold)' : undefined

  const lockSlash =
    locked && !isSelected ? (
      <line
        x1={x - bodyR * 0.6}
        y1={y - bodyR * 0.6}
        x2={x + bodyR * 0.6}
        y2={y + bodyR * 0.6}
        stroke="#ef4444"
        strokeOpacity="0.7"
        strokeWidth={2.5 * treeScale}
      />
    ) : null

  if (type === 'ability_choice' || type === 'ability') {
    const lobeR = (bodyR * 24) / 44
    const off = (bodyR * 20) / 44
    const coreR = (bodyR * 30) / 44
    const strokePaint = allocated ? '#ffe58f' : 'url(#sv-frame-gold)'
    const strokeW = (allocated ? 4.2 : 2.8) * treeScale
    const glyphColor = allocated ? '#fff6cc' : available ? '#e6bd64' : '#9c7a34'
    const glyphScale = bodyR / 44

    return (
      <g filter={pickedGoldFilter}>
        <circle cx={x} cy={y - off} r={lobeR} fill="url(#sv-fill-gold)" stroke={strokePaint} strokeWidth={strokeW} />
        <circle cx={x + off} cy={y} r={lobeR} fill="url(#sv-fill-gold)" stroke={strokePaint} strokeWidth={strokeW} />
        <circle cx={x} cy={y + off} r={lobeR} fill="url(#sv-fill-gold)" stroke={strokePaint} strokeWidth={strokeW} />
        <circle cx={x - off} cy={y} r={lobeR} fill="url(#sv-fill-gold)" stroke={strokePaint} strokeWidth={strokeW} />
        <circle cx={x} cy={y} r={coreR} fill="url(#sv-fill-gold)" stroke={strokePaint} strokeWidth={(allocated ? 3.2 : 2) * treeScale} />
        {renderScaledNodeGlyph(node, glyphColor, archetype, glyphScale)}

        {/* Primary (F) / Secondary (G) slot badge on allocated Sisters Acts of Faith */}
        {ev.actSlot && (
          <g transform={`translate(${x}, ${y + bodyR + 8})`}>
            <rect
              x={-22}
              y={-9}
              width={44}
              height={17}
              rx={4}
              fill="#171207"
              stroke="#f2c45a"
              strokeWidth="1.6"
            />
            <text
              x={0}
              y={3.5}
              textAnchor="middle"
              fill="#fde68a"
              fontSize="11"
              fontWeight="800"
              letterSpacing="0.5"
            >
              SLOT {ev.actSlot}
            </text>
          </g>
        )}
        {lockSlash}
      </g>
    )
  }

  if (type === 'ability_choice_modifier' || type === 'ability_modifier') {
    const lobeR = (bodyR * 14.5) / 28
    const off = (bodyR * 12) / 28
    const coreR = (bodyR * 19.5) / 28
    const strokePaint = allocated ? '#ffe58f' : 'url(#sv-frame-gold)'
    const glyphColor = allocated ? '#fff6cc' : available ? '#e2b659' : '#8b6c2c'
    return (
      <g filter={pickedGoldFilter}>
        <circle cx={x} cy={y - off} r={lobeR} fill="url(#sv-fill-gold)" stroke={strokePaint} strokeWidth={(allocated ? 3.2 : 2.1) * treeScale} />
        <circle cx={x + off} cy={y} r={lobeR} fill="url(#sv-fill-gold)" stroke={strokePaint} strokeWidth={(allocated ? 3.2 : 2.1) * treeScale} />
        <circle cx={x} cy={y + off} r={lobeR} fill="url(#sv-fill-gold)" stroke={strokePaint} strokeWidth={(allocated ? 3.2 : 2.1) * treeScale} />
        <circle cx={x - off} cy={y} r={lobeR} fill="url(#sv-fill-gold)" stroke={strokePaint} strokeWidth={(allocated ? 3.2 : 2.1) * treeScale} />
        <circle cx={x} cy={y} r={coreR} fill="url(#sv-fill-gold)" stroke={strokePaint} strokeWidth={(allocated ? 2.6 : 1.6) * treeScale} />
        {renderScaledNodeGlyph(node, glyphColor, archetype, treeScale)}
        {lockSlash}
      </g>
    )
  }

  if (type === 'tactical') {
    const strokePaint = allocated ? '#fde047' : 'url(#sv-frame-amber)'
    const glyphColor = allocated ? '#fff7ed' : available ? '#fed7aa' : '#c26935'
    const d = bodyR * 0.96
    return (
      <g filter={pickedGoldFilter}>
        <polygon
          points={`${x},${y - d} ${x + d},${y} ${x},${y + d} ${x - d},${y}`}
          fill="url(#sv-fill-amber)"
          stroke={strokePaint}
          strokeWidth={(allocated ? 4.2 : 3) * treeScale}
          strokeLinejoin="round"
        />
        <circle
          cx={x}
          cy={y}
          r={bodyR - 8 * treeScale}
          fill="url(#sv-fill-amber)"
          stroke={allocated ? '#fde68a' : '#fdba74'}
          strokeOpacity={allocated ? 0.85 : 0.45}
          strokeWidth={1.6 * treeScale}
        />
        {renderScaledNodeGlyph(node, glyphColor, archetype, treeScale)}
        {lockSlash}
      </g>
    )
  }

  if (type === 'tactical_modifier') {
    const strokePaint = allocated ? '#fde047' : 'url(#sv-frame-amber)'
    const glyphColor = allocated ? '#fff7ed' : available ? '#fed7aa' : '#b86230'
    return (
      <g filter={pickedGoldFilter}>
        <circle cx={x} cy={y} r={bodyR} fill="url(#sv-fill-amber)" stroke={strokePaint} strokeWidth={(allocated ? 3.8 : 2.5) * treeScale} />
        <circle cx={x} cy={y} r={bodyR - 5.5 * treeScale} fill="none" stroke="#fdba74" strokeOpacity="0.4" strokeWidth={1.2 * treeScale} />
        {renderScaledNodeGlyph(node, glyphColor, archetype, treeScale)}
        {lockSlash}
      </g>
    )
  }

  if (type === 'aura') {
    const strokePaint = allocated ? '#fde047' : 'url(#sv-frame-teal)'
    const glyphColor = allocated ? '#f0fdfa' : available ? '#ccfbf1' : '#5ea89f'
    return (
      <g filter={pickedGoldFilter}>
        <circle cx={x} cy={y} r={bodyR} fill="url(#sv-fill-teal)" stroke={strokePaint} strokeWidth={(allocated ? 4.2 : 3) * treeScale} />
        <circle
          cx={x}
          cy={y}
          r={bodyR - 7 * treeScale}
          fill="none"
          stroke={allocated ? '#fde68a' : '#99f6e4'}
          strokeOpacity={allocated ? 0.85 : 0.5}
          strokeWidth={1.7 * treeScale}
        />
        {renderScaledNodeGlyph(node, glyphColor, archetype, treeScale)}
        {lockSlash}
      </g>
    )
  }

  if (type === 'start') {
    return (
      <g>
        <circle cx={x} cy={y} r={bodyR} fill="#1b2330" stroke="url(#sv-frame-silver)" strokeWidth={4.8 * treeScale} />
        <circle cx={x} cy={y} r={bodyR - 8 * treeScale} fill="#111722" stroke="#cbd5e1" strokeOpacity="0.6" strokeWidth={1.8 * treeScale} />
        {renderScaledNodeGlyph(node, '#e2e8f0', archetype, treeScale)}
      </g>
    )
  }

  if (type === 'keystone') {
    const strokePaint = allocated ? '#fde047' : 'url(#sv-frame-purple)'
    const glyphColor = allocated ? '#fef3c7' : available ? '#f3e8ff' : '#a87ad4'
    return (
      <g filter={pickedGoldFilter}>
        <circle cx={x} cy={y} r={bodyR} fill="url(#sv-fill-purple)" stroke={strokePaint} strokeWidth={(allocated ? 4.4 : 3.2) * treeScale} />
        <circle
          cx={x}
          cy={y}
          r={bodyR - 7 * treeScale}
          fill="none"
          stroke={allocated ? '#fde68a' : '#e9d5ff'}
          strokeOpacity={allocated ? 0.85 : 0.45}
          strokeWidth={1.6 * treeScale}
        />
        {renderScaledNodeGlyph(node, glyphColor, archetype, treeScale)}
        {lockSlash}
      </g>
    )
  }

  if (type === 'keystone_modifier') {
    const strokePaint = allocated ? '#fde047' : 'url(#sv-frame-purple)'
    const glyphColor = allocated ? '#fef3c7' : available ? '#e9d5ff' : '#9568bf'
    return (
      <g filter={pickedGoldFilter}>
        <circle cx={x} cy={y} r={bodyR} fill="url(#sv-fill-purple)" stroke={strokePaint} strokeWidth={(allocated ? 3.8 : 2.5) * treeScale} />
        <circle cx={x} cy={y} r={bodyR - 5.5 * treeScale} fill="none" stroke="#e9d5ff" strokeOpacity="0.35" strokeWidth={1.1 * treeScale} />
        {renderScaledNodeGlyph(node, glyphColor, archetype, treeScale)}
        {lockSlash}
      </g>
    )
  }

  if (type === 'stat') {
    const strokePaint = allocated ? '#f5cb69' : 'url(#sv-frame-silver)'
    const glyphColor = allocated ? '#fffbeb' : available ? '#e2e8f0' : '#94a3b8'
    return (
      <g filter={pickedGoldFilter}>
        <circle cx={x} cy={y} r={bodyR} fill="url(#sv-fill-slate)" stroke={strokePaint} strokeWidth={(allocated ? 3.6 : 2.4) * treeScale} />
        <circle
          cx={x}
          cy={y}
          r={bodyR - 4.5 * treeScale}
          fill="none"
          stroke={allocated ? '#fde68a' : '#cbd5e1'}
          strokeOpacity={allocated ? 0.8 : 0.35}
          strokeWidth={1.1 * treeScale}
        />
        {renderScaledNodeGlyph(node, glyphColor, archetype, treeScale)}
        {lockSlash}
      </g>
    )
  }

  // Standard Passive (`default`): Cyan core inside Silver ring (lights up with inner Gold frame when allocated!)
  const strokePaint = allocated ? '#f5cb69' : 'url(#sv-frame-silver)'
  const glyphColor = allocated ? '#fffbeb' : available ? '#e0f2fe' : '#67a5c2'
  return (
    <g filter={pickedGoldFilter}>
      <circle cx={x} cy={y} r={bodyR} fill="url(#sv-fill-cyan)" stroke={strokePaint} strokeWidth={(allocated ? 4.2 : 2.8) * treeScale} />
      <circle
        cx={x}
        cy={y}
        r={bodyR - 6 * treeScale}
        fill="none"
        stroke={allocated ? '#fde68a' : '#bae6fd'}
        strokeOpacity={allocated ? 0.85 : 0.42}
        strokeWidth={(allocated ? 1.8 : 1.1) * treeScale}
      />
      {renderScaledNodeGlyph(node, glyphColor, archetype, treeScale)}
      {lockSlash}
    </g>
  )
}

interface ViewBoxRect {
  x: number
  y: number
  w: number
  h: number
}

const VB_PAD_X = 110
const VB_PAD_Y = 110
const MIN_ZOOM = 1
const MAX_ZOOM = 4.2
const LOD_ZOOM_THRESHOLD = 1.85

function computeBaseViewBox(vault: VaultData): ViewBoxRect {
  const { minX, maxX, minY, maxY } = vault.meta.bounds
  return {
    x: minX - VB_PAD_X,
    y: minY - VB_PAD_Y,
    w: Math.max(400, maxX - minX + VB_PAD_X * 2),
    h: Math.max(400, maxY - minY + VB_PAD_Y * 2),
  }
}

function getNodeKeyPairSummary(
  node: VaultNode,
  vault: VaultData,
  taxonomy: VaultTaxonomy,
): string | null {
  if (node.id === ROOT_NODE_ID) {
    if (vault.meta.innateAura) {
      return `Innate Aura · ${vault.meta.innateAura.name}`
    }
    return `${vault.meta.displayName ?? 'Class'} Base Kit`
  }
  if (node.pairs.length === 0) return null

  const byTrigger = new Map<string, string[]>()
  for (const pair of node.pairs) {
    const trigLabel = taxonomy.keywordById[pair.trigger]?.label ?? pair.trigger
    const effLabel = taxonomy.keywordById[pair.effect]?.label ?? pair.effect
    const list = byTrigger.get(trigLabel) ?? []
    if (!list.includes(effLabel)) list.push(effLabel)
    byTrigger.set(trigLabel, list)
  }

  const firstEntry = byTrigger.entries().next().value as [string, string[]] | undefined
  if (!firstEntry) return null
  const [trig, effs] = firstEntry
  const extraCount = byTrigger.size - 1
  const effText = effs.slice(0, 3).join(' + ') + (effs.length > 3 ? '…' : '')
  return `${trig} → ${effText}${extraCount > 0 ? ` (+${extraCount})` : ''}`
}

function clampPan(panX: number, panY: number, zoom: number, baseVb: ViewBoxRect) {
  const vw = baseVb.w / zoom
  const vh = baseVb.h / zoom
  const minX = baseVb.x - vw * 0.15
  const maxX = baseVb.x + baseVb.w - vw * 0.85
  const minY = baseVb.y - vh * 0.1
  const maxY = baseVb.y + baseVb.h - vh * 0.9
  return {
    x: Math.max(minX, Math.min(maxX, panX)),
    y: Math.max(minY, Math.min(maxY, panY)),
  }
}

export function SkillTreeSvg({
  vault,
  taxonomy,
  pickedSet,
  evaluations,
  selectedNodeId,
  hoveredNodeId,
  hoveredKeywordId,
  activeFilters,
  onHoverNode,
  onSelectNode,
  onToggleAllocateNode,
}: SkillTreeSvgProps) {
  const baseVb = useMemo(() => computeBaseViewBox(vault), [vault])
  const [zoom, setZoom] = useState(1)
  const [pan, setPan] = useState(() => ({ x: baseVb.x, y: baseVb.y }))
  const [isDragging, setIsDragging] = useState(false)

  const svgRef = useRef<SVGSVGElement>(null)
  const dragStateRef = useRef<{
    active: boolean
    moved: boolean
    startClientX: number
    startClientY: number
    startPanX: number
    startPanY: number
  }>({
    active: false,
    moved: false,
    startClientX: 0,
    startClientY: 0,
    startPanX: baseVb.x,
    startPanY: baseVb.y,
  })
  const suppressNextClickRef = useRef(false)

  const viewW = baseVb.w / zoom
  const viewH = baseVb.h / zoom

  const applyZoomAtPoint = useCallback(
    (nextZoomRaw: number, clientX?: number, clientY?: number) => {
      const nextZoom = Math.max(MIN_ZOOM, Math.min(MAX_ZOOM, nextZoomRaw))
      if (nextZoom <= MIN_ZOOM + 0.01) {
        setZoom(1)
        setPan({ x: baseVb.x, y: baseVb.y })
        return
      }

      const svg = svgRef.current
      if (!svg || clientX === undefined || clientY === undefined) {
        setPan((prev) => {
          const cx = prev.x + baseVb.w / zoom / 2
          const cy = prev.y + baseVb.h / zoom / 2
          const nw = baseVb.w / nextZoom
          const nh = baseVb.h / nextZoom
          return clampPan(cx - nw / 2, cy - nh / 2, nextZoom, baseVb)
        })
        setZoom(nextZoom)
        return
      }

      const rect = svg.getBoundingClientRect()
      const rx = Math.max(0, Math.min(1, (clientX - rect.left) / rect.width))
      const ry = Math.max(0, Math.min(1, (clientY - rect.top) / rect.height))

      setPan((prev) => {
        const curW = baseVb.w / zoom
        const curH = baseVb.h / zoom
        const worldX = prev.x + rx * curW
        const worldY = prev.y + ry * curH
        const nw = baseVb.w / nextZoom
        const nh = baseVb.h / nextZoom
        return clampPan(worldX - rx * nw, worldY - ry * nh, nextZoom, baseVb)
      })
      setZoom(nextZoom)
    },
    [zoom, baseVb],
  )

  const handleWheel = useCallback(
    (e: WheelEvent<SVGSVGElement>) => {
      e.preventDefault()
      const factor = e.deltaY < 0 ? 1.18 : 1 / 1.18
      applyZoomAtPoint(zoom * factor, e.clientX, e.clientY)
    },
    [zoom, applyZoomAtPoint],
  )

  const handlePointerDown = useCallback(
    (e: PointerEvent<SVGSVGElement>) => {
      if (e.button !== 0) return
      dragStateRef.current = {
        active: true,
        moved: false,
        startClientX: e.clientX,
        startClientY: e.clientY,
        startPanX: pan.x,
        startPanY: pan.y,
      }
      setIsDragging(false)
    },
    [pan.x, pan.y],
  )

  const handlePointerMove = useCallback(
    (e: PointerEvent<SVGSVGElement>) => {
      const ds = dragStateRef.current
      if (!ds.active || !svgRef.current) return
      const dx = e.clientX - ds.startClientX
      const dy = e.clientY - ds.startClientY
      if (!ds.moved && Math.hypot(dx, dy) > 5) {
        ds.moved = true
        setIsDragging(true)
      }
      if (!ds.moved) return

      const rect = svgRef.current.getBoundingClientRect()
      const scaleX = viewW / rect.width
      const scaleY = viewH / rect.height
      const scale = Math.max(scaleX, scaleY)
      setPan(
        clampPan(
          ds.startPanX - dx * scale,
          ds.startPanY - dy * scale,
          zoom,
          baseVb,
        ),
      )
    },
    [viewW, viewH, zoom, baseVb],
  )

  const handlePointerUp = useCallback(() => {
    if (dragStateRef.current.moved) {
      suppressNextClickRef.current = true
      setTimeout(() => {
        suppressNextClickRef.current = false
      }, 60)
    }
    dragStateRef.current.active = false
    setIsDragging(false)
  }, [])

  const resetView = useCallback(() => {
    setZoom(1)
    setPan({ x: baseVb.x, y: baseVb.y })
  }, [baseVb])

  /**
   * 4-Tier Split Outer Ring & Highlight Priority Engine:
   *   1. Node Hover (synergy partners)
   *   2. Keyword Pill Hover (lights all nodes containing the hovered keyword)
   *   3. Active Filter Pill(s) (glows matching nodes without dimming the rest of the tree)
   *   4. Idle
   */
  const ringVisibilityState = useMemo(() => {
    if (hoveredNodeId !== null && hoveredNodeId !== ROOT_NODE_ID) {
      return {
        mode: 'node_hover' as const,
        litIds: getNodeSynergyPartners(hoveredNodeId, vault, taxonomy),
      }
    }

    if (hoveredKeywordId !== null) {
      const kw = taxonomy.keywordById[hoveredKeywordId]
      return {
        mode: 'pill_hover' as const,
        litIds: new Set<number>(kw ? kw.nodes : []),
      }
    }

    if (activeFilters.length > 0) {
      const set = new Set<number>()
      for (const fid of activeFilters) {
        const kw = taxonomy.keywordById[fid]
        if (kw) kw.nodes.forEach((id) => set.add(id))
      }
      return {
        mode: 'filter' as const,
        litIds: set,
      }
    }

    return {
      mode: 'idle' as const,
      litIds: new Set<number>(),
    }
  }, [hoveredNodeId, hoveredKeywordId, activeFilters, vault, taxonomy])

  const treeScale = useMemo(() => computeTreeRadiusScale(vault), [vault])

  // Precompute split dual-arc path segments + key Trigger->Effect summary once per class vault
  const arcsByNodeId = useMemo(() => {
    const map: Record<
      number,
      ReturnType<typeof buildSplitRingSegments> & {
        ringStroke: number
        ringR: number
        summaryLine: string | null
      }
    > = {}
    for (const node of vault.nodes) {
      const { ringR, ringStroke } = getNodeRadii(node, treeScale)
      const segs = buildSplitRingSegments(
        node.x,
        node.y,
        ringR,
        node.triggers,
        node.effects,
        4.5,
        taxonomy,
      )
      map[node.id] = {
        ...segs,
        ringStroke,
        ringR,
        summaryLine: getNodeKeyPairSummary(node, vault, taxonomy),
      }
    }
    return map
  }, [vault, taxonomy, treeScale])

  const branchLabels = useMemo(() => {
    if (vault.meta.branchLabels && vault.meta.branchLabels.length > 0) {
      return vault.meta.branchLabels
    }
    if (vault.meta.archetype === 'dauntless') {
      return DAUNTLESS_DEFAULT_BRANCH_LABELS
    }
    return []
  }, [vault])

  const isHoverHighlighting =
    ringVisibilityState.mode === 'node_hover' ||
    ringVisibilityState.mode === 'pill_hover'
  const isFilterMode = ringVisibilityState.mode === 'filter'
  const isZoomedIn = zoom >= LOD_ZOOM_THRESHOLD

  // Label target: hovered node takes priority over selected node
  const labelNodeId = hoveredNodeId ?? selectedNodeId
  const labelNode = labelNodeId !== null ? (taxonomy.nodeById[labelNodeId] ?? null) : null

  return (
    <div className="relative h-full w-full overflow-hidden select-none">
      <svg
        ref={svgRef}
        viewBox={`${pan.x} ${pan.y} ${viewW} ${viewH}`}
        preserveAspectRatio="xMidYMid meet"
        className={[
          'h-full w-full touch-none',
          isDragging ? 'cursor-grabbing' : zoom > 1 ? 'cursor-grab' : 'cursor-default',
        ].join(' ')}
        onWheel={handleWheel}
        onPointerDown={handlePointerDown}
        onPointerMove={handlePointerMove}
        onPointerUp={handlePointerUp}
        onPointerLeave={handlePointerUp}
        onClick={(e: MouseEvent<SVGSVGElement>) => {
          if (suppressNextClickRef.current) return
          if (e.target === e.currentTarget) {
            onSelectNode(null)
          }
        }}
      >
        <SvgMaterialDefs vault={vault} taxonomy={taxonomy} />

        {/* Dynamic branch / quadrant headers */}
        {branchLabels.length > 0 && (
          <g className="pointer-events-none" opacity={isHoverHighlighting ? 0.35 : 0.65}>
            {branchLabels.map((bl) => (
              <text
                key={`${bl.label}-${bl.x}-${bl.y}`}
                x={bl.x}
                y={bl.y}
                textAnchor="middle"
                fill="#94a3b8"
                fontSize="21"
                fontWeight="700"
                letterSpacing="3"
              >
                {bl.label.toUpperCase()}
              </text>
            ))}
          </g>
        )}

        {/* LAYER 1: Native Structural Parent->Child Edges */}
        <g className="pointer-events-none">
          {vault.edges.map(([aId, bId]) => {
            const a = taxonomy.nodeById[aId]
            const b = taxonomy.nodeById[bId]
            if (!a || !b) return null
            const aPicked = aId === ROOT_NODE_ID || pickedSet.has(aId)
            const bPicked = bId === ROOT_NODE_ID || pickedSet.has(bId)
            const bothPicked = aPicked && bPicked

            const edgeDimmed =
              isHoverHighlighting &&
              !ringVisibilityState.litIds.has(aId) &&
              !ringVisibilityState.litIds.has(bId)

            return (
              <line
                key={`${aId}-${bId}`}
                x1={a.x}
                y1={a.y}
                x2={b.x}
                y2={b.y}
                stroke={bothPicked ? '#c99b3b' : '#3a3022'}
                strokeWidth={bothPicked ? 5.2 : 3.2}
                strokeOpacity={edgeDimmed ? 0.25 : bothPicked ? 0.85 : 0.72}
                strokeLinecap="round"
              />
            )
          })}
        </g>

        {/* LAYER 2: All Skill Tree Nodes + Conditional Split Dual-Arc Outer Rings */}
        <g>
          {vault.nodes.map((node) => {
            const ev = evaluations[node.id]
            if (!ev) return null
            const isLit = ringVisibilityState.litIds.has(node.id)
            const showOuterSplitRing =
              node.id !== ROOT_NODE_ID &&
              (isHoverHighlighting || isFilterMode) &&
              isLit
            const isSelected = selectedNodeId === node.id
            const isPrimaryHovered = hoveredNodeId === node.id
            const isGoldFocused =
              isSelected || isPrimaryHovered || (isFilterMode && isLit)

            // Hover highlights dim non-synergy nodes; active filter keeps tree readable and glows matches
            let nodeOpacity = 1
            if (isHoverHighlighting) {
              nodeOpacity = isLit || node.id === ROOT_NODE_ID ? 1 : 0.25
            } else if (!ev.allocated && !ev.canAllocate && !(isFilterMode && isLit)) {
              nodeOpacity = ev.lockedByExclusive ? 0.38 : 0.72
            }

            const { leftTriggers, rightEffects, ringStroke, ringR, summaryLine } =
              arcsByNodeId[node.id]

            return (
              <g
                key={node.id}
                opacity={nodeOpacity}
                filter={isGoldFocused ? 'url(#sv-filter-focus-gold)' : undefined}
                className="cursor-pointer transition-opacity duration-150"
                onMouseEnter={() => onHoverNode(node.id)}
                onMouseLeave={() => onHoverNode(null)}
                onClick={(e) => {
                  e.stopPropagation()
                  if (suppressNextClickRef.current) return
                  onSelectNode(node.id)
                }}
                onDoubleClick={(e) => {
                  e.stopPropagation()
                  onToggleAllocateNode(node.id)
                }}
                onContextMenu={(e) => {
                  e.preventDefault()
                  e.stopPropagation()
                  onToggleAllocateNode(node.id)
                }}
              >
                {/* Gold Focus Halo (Selected, Sidebar/Tree Hovered, or Filter Match) */}
                {isGoldFocused && (
                  <circle
                    cx={node.x}
                    cy={node.y}
                    r={ringR + 8 * treeScale}
                    fill="none"
                    stroke="#fbbf24"
                    strokeWidth={(isSelected || isPrimaryHovered ? 3.5 : 2.6) * treeScale}
                    strokeOpacity={isSelected || isPrimaryHovered ? 0.95 : 0.8}
                  />
                )}

                {/* Reachable next-node subtle crisp indicator */}
                {!ev.allocated && ev.canAllocate && !isGoldFocused && (
                  <circle
                    cx={node.x}
                    cy={node.y}
                    r={ringR - 3 * treeScale}
                    fill="none"
                    stroke="#94a3b8"
                    strokeOpacity="0.45"
                    strokeWidth={1.4 * treeScale}
                    strokeDasharray="4 4"
                  />
                )}

                {/* Split Dual-Arc Outer Ring (Left 180° = Triggers, Right 180° = Effects) */}
                {showOuterSplitRing && (
                  <g className="pointer-events-none">
                    <circle
                      cx={node.x}
                      cy={node.y}
                      r={ringR}
                      fill="none"
                      stroke="#05070c"
                      strokeWidth={ringStroke + 3 * treeScale}
                      strokeOpacity="0.92"
                    />
                    {[...leftTriggers, ...rightEffects].map((seg) => (
                      <g key={`${node.id}-${seg.keywordId}`}>
                        <path
                          d={seg.d}
                          fill="none"
                          stroke={seg.paint}
                          strokeWidth={ringStroke}
                          strokeLinecap="round"
                          filter={seg.isNeon ? 'url(#sv-filter-neon)' : undefined}
                        />
                        {seg.isSparkle && (
                          <path
                            d={seg.d}
                            fill="none"
                            stroke="url(#sv-sparkle-glints)"
                            strokeWidth={Math.max(1, ringStroke - 0.5 * treeScale)}
                            strokeLinecap="round"
                          />
                        )}
                      </g>
                    ))}
                  </g>
                )}

                {/* Authentic Darktide Medallion */}
                {renderDarktideMedallion(node, ev, isSelected, vault.meta.archetype, treeScale)}

                {/* Zoomed-in LOD: Node Name + Key Trigger -> Effect directly beneath each node */}
                {isZoomedIn && (
                  <g className="pointer-events-none">
                    <text
                      x={node.x}
                      y={node.y + ringR + 15}
                      textAnchor="middle"
                      fill="#f8fafc"
                      fontSize="13"
                      fontWeight="700"
                      paintOrder="stroke"
                      stroke="#06090f"
                      strokeWidth="4"
                      strokeLinejoin="round"
                    >
                      {node.name}
                    </text>
                    {summaryLine && (
                      <text
                        x={node.x}
                        y={node.y + ringR + 29}
                        textAnchor="middle"
                        fill="#fcd34d"
                        fontSize="10.5"
                        fontWeight="600"
                        paintOrder="stroke"
                        stroke="#06090f"
                        strokeWidth="3.5"
                        strokeLinejoin="round"
                      >
                        {summaryLine}
                      </text>
                    )}
                  </g>
                )}
              </g>
            )
          })}
        </g>

        {/* Readable Floating Card on Hovered or Selected Node (especially in Wide-Shot) */}
        {labelNode && (!isZoomedIn || hoveredNodeId !== null) && (() => {
          const arcInfo = arcsByNodeId[labelNode.id]
          if (!arcInfo) return null
          const { ringR, summaryLine } = arcInfo
          const invScale = Math.max(0.5, 1 / Math.sqrt(zoom))
          const title = labelNode.faithCost
            ? `${labelNode.name} (${labelNode.faithCost} Faith)`
            : labelNode.name
          const sub = summaryLine ?? ''
          const charLen = Math.max(title.length, sub.length * 0.82)
          const boxW = Math.max(220, charLen * 13.5 + 36) * invScale
          const boxH = (sub ? 66 : 42) * invScale
          const edgePad = 12 * invScale
          const placeAbove = labelNode.y > pan.y + viewH - (boxH + ringR + 36 * invScale)
          const boxX = Math.max(
            pan.x + edgePad,
            Math.min(pan.x + viewW - boxW - edgePad, labelNode.x - boxW / 2),
          )
          const boxY = placeAbove
            ? labelNode.y - ringR - boxH - 16 * invScale
            : labelNode.y + ringR + 16 * invScale

          return (
            <g className="pointer-events-none">
              <rect
                x={boxX}
                y={boxY}
                width={boxW}
                height={boxH}
                rx={10 * invScale}
                fill="#090d16"
                fillOpacity="0.96"
                stroke="#fbbf24"
                strokeOpacity="0.9"
                strokeWidth={2.4 * invScale}
              />
              <text
                x={boxX + boxW / 2}
                y={boxY + 26 * invScale}
                textAnchor="middle"
                fill="#fef3c7"
                fontSize={22 * invScale}
                fontWeight="700"
              >
                {title}
              </text>
              {sub && (
                <text
                  x={boxX + boxW / 2}
                  y={boxY + 50 * invScale}
                  textAnchor="middle"
                  fill="#cbd5e1"
                  fontSize={16.5 * invScale}
                  fontWeight="600"
                >
                  {sub}
                </text>
              )}
            </g>
          )
        })()}
      </svg>

      {/* Subtle Bottom-Left Interaction Hint (Desktop) */}
      <div className="pointer-events-none absolute bottom-3 left-3 hidden rounded-lg border border-slate-800/80 bg-[#0A0E16]/85 px-2.5 py-1.5 text-[11px] text-slate-300 backdrop-blur-sm md:block">
        Click: Inspect · Double-click / Right-click: Allocate · Scroll: Zoom
      </div>

      {/* Floating Bottom-Right Zoom Controls */}
      <div className="absolute right-3 bottom-3 flex items-center gap-1 rounded-lg border border-slate-700/80 bg-[#0B1019]/90 p-1 shadow-lg backdrop-blur-sm">
        <button
          type="button"
          onClick={() => applyZoomAtPoint(zoom / 1.35)}
          disabled={zoom <= MIN_ZOOM}
          title="Zoom out"
          className="inline-flex h-7 w-7 items-center justify-center rounded text-sm font-bold text-slate-200 transition hover:bg-slate-800 disabled:opacity-40"
        >
          −
        </button>
        <span className="min-w-[44px] text-center font-mono text-[11px] font-semibold text-slate-300">
          {Math.round(zoom * 100)}%
        </span>
        <button
          type="button"
          onClick={() => applyZoomAtPoint(zoom * 1.35)}
          disabled={zoom >= MAX_ZOOM}
          title="Zoom in"
          className="inline-flex h-7 w-7 items-center justify-center rounded text-sm font-bold text-slate-200 transition hover:bg-slate-800 disabled:opacity-40"
        >
          +
        </button>
        {zoom > 1 && (
          <button
            type="button"
            onClick={resetView}
            className="ml-0.5 rounded border border-slate-700 bg-slate-800/80 px-2 py-1 text-[11px] font-semibold text-amber-200 transition hover:border-amber-400/60"
          >
            Fit
          </button>
        )}
      </div>
    </div>
  )
}
