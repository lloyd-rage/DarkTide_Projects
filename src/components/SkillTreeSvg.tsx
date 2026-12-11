import { useMemo } from 'react'
import { SvgMaterialDefs } from '../design/SvgMaterialDefs'
import { buildSplitRingSegments } from '../design/splitRing'
import { KEYWORD_BY_ID } from '../design/taxonomy'
import {
  ROOT_NODE_ID,
  getNodeSynergyPartners,
  type NodeEvaluation,
} from '../engine/treeRules'
import { VAULT, type VaultNode } from '../types/vault'

export interface SkillTreeSvgProps {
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
 * Node base frame radius & split outer-ring radius in native Darktide tree coordinates (`X: 395..1835`, `Y: 369..2945`).
 * Closest node centers are `90.0` units apart (Keystone Modifier rows), so max outer ring radius `<= 40` guarantees
 * zero overlap across all 102 nodes while keeping icons crisp and legible in a fixed full-tree overview!
 */
function getNodeRadii(node: VaultNode): { bodyR: number; ringR: number; ringStroke: number } {
  switch (node.type) {
    case 'start':
      return { bodyR: 46, ringR: 56, ringStroke: 6 }
    case 'ability_choice':
      return { bodyR: 44, ringR: 58, ringStroke: 6.5 }
    case 'ability_choice_modifier':
      return { bodyR: 28, ringR: 38, ringStroke: 5.5 }
    case 'keystone':
      return { bodyR: 40, ringR: 51, ringStroke: 6.5 }
    case 'keystone_modifier':
      return { bodyR: 27, ringR: 36.5, ringStroke: 5.2 }
    default:
      return { bodyR: 29, ringR: 39.5, ringStroke: 5.5 }
  }
}

/**
 * Crisp engraved vector glyph inside each medallion so every node type & mechanic is visually distinct
 * at full-tree scale without external texture dependencies.
 */
function renderNodeGlyph(node: VaultNode, color: string) {
  const { x, y, type, id, effects, triggers } = node

  if (type === 'start') {
    // Sisters Novitiate Fleur-de-Lis / Ecclesiarchy Sunburst crest
    return (
      <g stroke={color} fill="none" strokeWidth="2.4" strokeLinecap="round" strokeLinejoin="round">
        <circle cx={x} cy={y} r={14} strokeOpacity="0.6" />
        <path d={`M ${x} ${y - 20} L ${x + 5} ${y - 4} L ${x + 19} ${y} L ${x + 5} ${y + 4} L ${x} ${y + 20} L ${x - 5} ${y + 4} L ${x - 19} ${y} L ${x - 5} ${y - 4} Z`} fill={color} fillOpacity="0.28" />
        <circle cx={x} cy={y} r={4.5} fill={color} />
      </g>
    )
  }

  // Dedicated glyphs for the 6 Acts of Faith
  if (type === 'ability_choice') {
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

  if (type === 'keystone') {
    // Ornate 4-point cross / reliquary sigil
    return (
      <g stroke={color} strokeWidth="2.6" fill={color} fillOpacity="0.26" strokeLinejoin="round">
        <polygon points={`${x},${y - 17} ${x + 6},${y - 6} ${x + 17},${y} ${x + 6},${y + 6} ${x},${y + 17} ${x - 6},${y + 6} ${x - 17},${y} ${x - 6},${y - 6}`} />
        <circle cx={x} cy={y} r={4.5} fill={color} />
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
 * Renders the authentic Darktide frame geometry per node type matching the Games Lantern / in-game tree:
 *   - Acts of Faith (`ability_choice`): Large Gold 4-lobed quatrefoil + F/G badge when allocated
 *   - Act Modifiers (`ability_choice_modifier`): Small Gold four-petal ring on the outer arch
 *   - Root (`start`): Ornate Silver medallion
 *   - Passives (`default`): Cyan medallion inside ornate Silver ring
 *   - Keystones (`keystone`): Large Purple medallion
 *   - Keystone Modifiers (`keystone_modifier`): Medium Purple ring clustered below each Keystone
 */
function renderDarktideMedallion(
  node: VaultNode,
  ev: NodeEvaluation,
  isSelected: boolean,
) {
  const { x, y, type } = node
  const { bodyR } = getNodeRadii(node)
  const allocated = ev.allocated
  const available = ev.canAllocate
  const locked = ev.lockedByExclusive

  const pickedGoldFilter = allocated && type !== 'start' ? 'url(#sv-filter-picked-gold)' : undefined

  if (type === 'ability_choice') {
    const lobeR = 24
    const off = 20
    const strokePaint = allocated ? '#ffe58f' : 'url(#sv-frame-gold)'
    const strokeW = allocated ? 4.2 : 2.8
    const glyphColor = allocated ? '#fff6cc' : available ? '#e6bd64' : '#9c7a34'

    return (
      <g filter={pickedGoldFilter}>
        <circle cx={x} cy={y - off} r={lobeR} fill="url(#sv-fill-gold)" stroke={strokePaint} strokeWidth={strokeW} />
        <circle cx={x + off} cy={y} r={lobeR} fill="url(#sv-fill-gold)" stroke={strokePaint} strokeWidth={strokeW} />
        <circle cx={x} cy={y + off} r={lobeR} fill="url(#sv-fill-gold)" stroke={strokePaint} strokeWidth={strokeW} />
        <circle cx={x - off} cy={y} r={lobeR} fill="url(#sv-fill-gold)" stroke={strokePaint} strokeWidth={strokeW} />
        <circle cx={x} cy={y} r={30} fill="url(#sv-fill-gold)" stroke={strokePaint} strokeWidth={allocated ? 3.2 : 2} />
        {renderNodeGlyph(node, glyphColor)}

        {/* Primary (F) / Secondary (G) slot badge on allocated Acts of Faith */}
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
      </g>
    )
  }

  if (type === 'ability_choice_modifier') {
    const lobeR = 14.5
    const off = 12
    const strokePaint = allocated ? '#ffe58f' : 'url(#sv-frame-gold)'
    const glyphColor = allocated ? '#fff6cc' : available ? '#e2b659' : '#8b6c2c'
    return (
      <g filter={pickedGoldFilter}>
        <circle cx={x} cy={y - off} r={lobeR} fill="url(#sv-fill-gold)" stroke={strokePaint} strokeWidth={allocated ? 3.2 : 2.1} />
        <circle cx={x + off} cy={y} r={lobeR} fill="url(#sv-fill-gold)" stroke={strokePaint} strokeWidth={allocated ? 3.2 : 2.1} />
        <circle cx={x} cy={y + off} r={lobeR} fill="url(#sv-fill-gold)" stroke={strokePaint} strokeWidth={allocated ? 3.2 : 2.1} />
        <circle cx={x - off} cy={y} r={lobeR} fill="url(#sv-fill-gold)" stroke={strokePaint} strokeWidth={allocated ? 3.2 : 2.1} />
        <circle cx={x} cy={y} r={19.5} fill="url(#sv-fill-gold)" stroke={strokePaint} strokeWidth={allocated ? 2.6 : 1.6} />
        {renderNodeGlyph(node, glyphColor)}
      </g>
    )
  }

  if (type === 'start') {
    return (
      <g>
        <circle cx={x} cy={y} r={bodyR} fill="#1b2330" stroke="url(#sv-frame-silver)" strokeWidth="4.8" />
        <circle cx={x} cy={y} r={bodyR - 8} fill="#111722" stroke="#cbd5e1" strokeOpacity="0.6" strokeWidth="1.8" />
        {renderNodeGlyph(node, '#e2e8f0')}
      </g>
    )
  }

  if (type === 'keystone') {
    const strokePaint = allocated ? '#fde047' : 'url(#sv-frame-purple)'
    const glyphColor = allocated ? '#fef3c7' : available ? '#f3e8ff' : '#a87ad4'
    return (
      <g filter={pickedGoldFilter}>
        <circle cx={x} cy={y} r={bodyR} fill="url(#sv-fill-purple)" stroke={strokePaint} strokeWidth={allocated ? 4.4 : 3.2} />
        <circle
          cx={x}
          cy={y}
          r={bodyR - 7}
          fill="none"
          stroke={allocated ? '#fde68a' : '#e9d5ff'}
          strokeOpacity={allocated ? 0.85 : 0.45}
          strokeWidth="1.6"
        />
        {renderNodeGlyph(node, glyphColor)}
      </g>
    )
  }

  if (type === 'keystone_modifier') {
    const strokePaint = allocated ? '#fde047' : 'url(#sv-frame-purple)'
    const glyphColor = allocated ? '#fef3c7' : available ? '#e9d5ff' : '#9568bf'
    return (
      <g filter={pickedGoldFilter}>
        <circle cx={x} cy={y} r={bodyR} fill="url(#sv-fill-purple)" stroke={strokePaint} strokeWidth={allocated ? 3.8 : 2.5} />
        <circle cx={x} cy={y} r={bodyR - 5.5} fill="none" stroke="#e9d5ff" strokeOpacity="0.35" strokeWidth="1.1" />
        {renderNodeGlyph(node, glyphColor)}
      </g>
    )
  }

  // Standard Passive (`default`): Cyan core inside Silver ring (lights up with inner Gold frame when allocated!)
  const strokePaint = allocated ? '#f5cb69' : 'url(#sv-frame-silver)'
  const glyphColor = allocated ? '#fffbeb' : available ? '#e0f2fe' : '#67a5c2'
  return (
    <g filter={pickedGoldFilter}>
      <circle cx={x} cy={y} r={bodyR} fill="url(#sv-fill-cyan)" stroke={strokePaint} strokeWidth={allocated ? 4.2 : 2.8} />
      <circle
        cx={x}
        cy={y}
        r={bodyR - 6}
        fill="none"
        stroke={allocated ? '#fde68a' : '#bae6fd'}
        strokeOpacity={allocated ? 0.85 : 0.42}
        strokeWidth={allocated ? 1.8 : 1.1}
      />
      {renderNodeGlyph(node, glyphColor)}

      {/* Subtle lock slash indicator when mutually excluded */}
      {locked && !isSelected && (
        <line
          x1={x - bodyR * 0.6}
          y1={y - bodyR * 0.6}
          x2={x + bodyR * 0.6}
          y2={y + bodyR * 0.6}
          stroke="#ef4444"
          strokeOpacity="0.7"
          strokeWidth="2.5"
        />
      )}
    </g>
  )
}

export function SkillTreeSvg({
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
  /**
   * 4-Tier Split Outer Ring & Highlight Priority Engine (UX_UI_SSOT §4):
   *   1. Node Hover (Highest Priority — overrides & dims active Filter highlights; lights hovered node + all synergy partners)
   *   2. Keyword Pill Hover (lights all nodes containing the hovered keyword)
   *   3. Active Filter Pill(s) (ANY / OR matching — lights all nodes matching any active filter pill)
   *   4. Idle (No Hover, No Filter — NO split outer rings on any node!)
   */
  const ringVisibilityState = useMemo(() => {
    if (hoveredNodeId !== null && hoveredNodeId !== ROOT_NODE_ID) {
      return {
        mode: 'node_hover' as const,
        litIds: getNodeSynergyPartners(hoveredNodeId),
      }
    }

    if (hoveredKeywordId !== null) {
      const kw = KEYWORD_BY_ID[hoveredKeywordId]
      return {
        mode: 'pill_hover' as const,
        litIds: new Set<number>(kw ? kw.nodes : []),
      }
    }

    if (activeFilters.length > 0) {
      const set = new Set<number>()
      for (const fid of activeFilters) {
        const kw = KEYWORD_BY_ID[fid]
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
  }, [hoveredNodeId, hoveredKeywordId, activeFilters])

  // Precompute split dual-arc path segments once for all 102 nodes
  const arcsByNodeId = useMemo(() => {
    const map: Record<
      number,
      ReturnType<typeof buildSplitRingSegments> & { ringStroke: number; ringR: number }
    > = {}
    for (const node of VAULT.nodes) {
      const { ringR, ringStroke } = getNodeRadii(node)
      const segs = buildSplitRingSegments(
        node.x,
        node.y,
        ringR,
        node.triggers,
        node.effects,
        4.5,
      )
      map[node.id] = { ...segs, ringStroke, ringR }
    }
    return map
  }, [])

  const isHighlighting = ringVisibilityState.mode !== 'idle'

  return (
    <svg
      viewBox="305 285 1620 2755"
      preserveAspectRatio="xMidYMid meet"
      className="h-full w-full select-none"
      onClick={() => onSelectNode(null)}
    >
      <SvgMaterialDefs />

      {/* Subtle branch column headers matching the 3 lower paths */}
      <g className="pointer-events-none" opacity={isHighlighting ? 0.35 : 0.65}>
        <text
          x={575}
          y={1375}
          textAnchor="middle"
          fill="#94a3b8"
          fontSize="21"
          fontWeight="700"
          letterSpacing="3"
        >
          SAINTED RELIQUAE
        </text>
        <text
          x={1115}
          y={1535}
          textAnchor="middle"
          fill="#94a3b8"
          fontSize="21"
          fontWeight="700"
          letterSpacing="3"
        >
          GOD EMPEROR&apos;S BEACON
        </text>
        <text
          x={1655}
          y={1375}
          textAnchor="middle"
          fill="#94a3b8"
          fontSize="21"
          fontWeight="700"
          letterSpacing="3"
        >
          AUTO-CHASTISE
        </text>
      </g>

      {/* LAYER 1: 188 Native Structural Parent->Child Edges ONLY (Zero Synergy Connector Lines!) */}
      <g className="pointer-events-none">
        {VAULT.edges.map(([aId, bId]) => {
          const a = VAULT.nodes[aId]
          const b = VAULT.nodes[bId]
          const aPicked = aId === ROOT_NODE_ID || pickedSet.has(aId)
          const bPicked = bId === ROOT_NODE_ID || pickedSet.has(bId)
          const bothPicked = aPicked && bPicked

          // Dim unrelated edges gently while a highlight/filter is active
          const edgeDimmed =
            isHighlighting &&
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

      {/* LAYER 2: All 102 Skill Tree Nodes + Conditional Split Dual-Arc Outer Rings */}
      <g>
        {VAULT.nodes.map((node) => {
          const ev = evaluations[node.id]
          const isLit = ringVisibilityState.litIds.has(node.id)
          const showOuterSplitRing =
            node.id !== ROOT_NODE_ID && isHighlighting && isLit
          const isSelected = selectedNodeId === node.id
          const isPrimaryHovered = hoveredNodeId === node.id

          // Opacity logic honoring strict priority & idle legibility
          let nodeOpacity = 1
          if (isHighlighting) {
            nodeOpacity = isLit || node.id === ROOT_NODE_ID ? 1 : 0.22
          } else if (!ev.allocated && !ev.canAllocate) {
            nodeOpacity = ev.lockedByExclusive ? 0.35 : 0.62
          }

          const { leftTriggers, rightEffects, ringStroke, ringR } =
            arcsByNodeId[node.id]

          return (
            <g
              key={node.id}
              opacity={nodeOpacity}
              className="cursor-pointer transition-opacity duration-150"
              onMouseEnter={() => onHoverNode(node.id)}
              onMouseLeave={() => onHoverNode(null)}
              onClick={(e) => {
                e.stopPropagation()
                onSelectNode(node.id)
              }}
              onDoubleClick={(e) => {
                e.stopPropagation()
                onToggleAllocateNode(node.id)
              }}
            >
              {/* Selected / Pinned Tooltip indicator halo */}
              {isSelected && (
                <circle
                  cx={node.x}
                  cy={node.y}
                  r={ringR + 9}
                  fill="none"
                  stroke="#fbbf24"
                  strokeWidth="2.8"
                  strokeDasharray="7 5"
                />
              )}

              {/* Hovered focal node bright inner halo */}
              {isPrimaryHovered && (
                <circle
                  cx={node.x}
                  cy={node.y}
                  r={ringR + 7}
                  fill="none"
                  stroke="#ffffff"
                  strokeOpacity="0.75"
                  strokeWidth="2.4"
                />
              )}

              {/* Split Dual-Arc Outer Ring (Left 180° = Triggers, Right 180° = Effects) */}
              {showOuterSplitRing && (
                <g className="pointer-events-none">
                  {/* Dark backing track behind split arcs for crisp contrast */}
                  <circle
                    cx={node.x}
                    cy={node.y}
                    r={ringR}
                    fill="none"
                    stroke="#05070c"
                    strokeWidth={ringStroke + 3}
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
                          strokeWidth={ringStroke - 0.5}
                          strokeLinecap="round"
                        />
                      )}
                    </g>
                  ))}
                </g>
              )}

              {/* Authentic Darktide Medallion */}
              {renderDarktideMedallion(node, ev, isSelected)}
            </g>
          )
        })}
      </g>

      {/* Lightweight Floating Name Tag on Hovered Node (Not a full tooltip — full tooltip is Click-Only on Left!) */}
      {hoveredNodeId !== null && VAULT.nodes[hoveredNodeId] && (() => {
        const hn = VAULT.nodes[hoveredNodeId]
        const { ringR } = getNodeRadii(hn)
        const label = hn.faithCost ? `${hn.name} (${hn.faithCost} Faith)` : hn.name
        const boxW = Math.max(150, label.length * 11.2 + 28)
        const placeAbove = hn.y > 2780
        const boxX = Math.max(320, Math.min(1910 - boxW, hn.x - boxW / 2))
        const boxY = placeAbove ? hn.y - ringR - 48 : hn.y + ringR + 14

        return (
          <g className="pointer-events-none">
            <rect
              x={boxX}
              y={boxY}
              width={boxW}
              height={34}
              rx={7}
              fill="#0c111b"
              fillOpacity="0.95"
              stroke="#d4aa50"
              strokeOpacity="0.7"
              strokeWidth="1.8"
            />
            <text
              x={boxX + boxW / 2}
              y={boxY + 22}
              textAnchor="middle"
              fill="#f8fafc"
              fontSize="17"
              fontWeight="600"
            >
              {label}
            </text>
          </g>
        )
      })()}
    </svg>
  )
}
