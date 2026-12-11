import { useMemo, useState } from 'react'
import { NODE_BY_ID, getNodeAccentColor } from '../design/taxonomy'
import {
  aggregateBuildSummary,
  type BuildKeywordSummary,
  type BuildNodeContribution,
} from '../engine/buildStats'
import { getActOfFaithSlots } from '../engine/treeRules'
import { VAULT } from '../types/vault'
import { KeywordPill } from './KeywordPill'

export interface BuildSummaryPanelProps {
  pickedIds: readonly number[]
  selectedNodeId: number | null
  activeFilters: readonly string[]
  onToggleFilter: (keywordId: string) => void
  onHoverKeyword: (keywordId: string | null) => void
  onHoverNode: (nodeId: number | null) => void
  onSelectNode: (nodeId: number) => void
}

const BUCKET_META: {
  key: 'always_on' | 'active_trigger' | 'reactive_trigger'
  label: string
}[] = [
  { key: 'always_on', label: 'Always-On' },
  { key: 'active_trigger', label: 'Active Trigger' },
  { key: 'reactive_trigger', label: 'Reactive Trigger' },
]

function NodeChipButton({
  contrib,
  isSelected,
  onHoverNode,
  onSelectNode,
}: {
  contrib: BuildNodeContribution
  isSelected: boolean
  onHoverNode: (nodeId: number | null) => void
  onSelectNode: (nodeId: number) => void
}) {
  const { node, value, unit } = contrib
  const suffix =
    value !== null
      ? unit === '%'
        ? ` (+${value}%)`
        : unit === 'stacks'
          ? ` (${value} stk)`
          : unit === 'flat'
            ? ` (+${value})`
            : unit === 's'
              ? ` (${value}s)`
              : ''
      : ''

  return (
    <button
      type="button"
      title={contrib.conditionSummary}
      onMouseEnter={() => onHoverNode(node.id)}
      onMouseLeave={() => onHoverNode(null)}
      onClick={() => onSelectNode(node.id)}
      style={{ color: getNodeAccentColor(node) }}
      className={[
        'rounded-md border px-2 py-0.5 text-left text-xs font-semibold transition',
        isSelected
          ? 'border-amber-400 bg-amber-500/15'
          : 'border-slate-700/85 bg-[#090D14] hover:border-amber-400/60 hover:bg-slate-900',
      ].join(' ')}
    >
      <span>{node.name}</span>
      {suffix && <span className="ml-0.5 text-[11px] opacity-85">{suffix}</span>}
    </button>
  )
}

function ExpandableBuildPillCard({
  item,
  expanded,
  onToggleExpand,
  selectedNodeId,
  activeFilters,
  onToggleFilter,
  onHoverKeyword,
  onHoverNode,
  onSelectNode,
}: {
  item: BuildKeywordSummary
  expanded: boolean
  onToggleExpand: () => void
  selectedNodeId: number | null
  activeFilters: readonly string[]
  onToggleFilter: (keywordId: string) => void
  onHoverKeyword: (keywordId: string | null) => void
  onHoverNode: (nodeId: number | null) => void
  onSelectNode: (nodeId: number) => void
}) {
  const { keyword, selectedCount, totalCount, statBadge, statDetail, groupedNodes } =
    item

  return (
    <div className="rounded-lg border border-slate-800/90 bg-[#0B1019]/95 transition hover:border-slate-700">
      {/* Row Header: Click anywhere on row to expand dropdown; click filter icon to pin in Filter Bar */}
      <div
        role="button"
        tabIndex={0}
        onClick={onToggleExpand}
        onKeyDown={(e) => {
          if (e.key === 'Enter' || e.key === ' ') {
            e.preventDefault()
            onToggleExpand()
          }
        }}
        onMouseEnter={() => onHoverKeyword(keyword.id)}
        onMouseLeave={() => onHoverKeyword(null)}
        className="flex cursor-pointer flex-wrap items-center justify-between gap-2 px-2.5 py-2"
      >
        <div className="flex min-w-0 flex-wrap items-center gap-2">
          <KeywordPill
            keywordId={keyword.id}
            size="xs"
            active={activeFilters.includes(keyword.id)}
          />
          {statBadge && (
            <span className="text-xs font-semibold text-slate-200">
              {statBadge}
            </span>
          )}
        </div>

        <div className="flex items-center gap-2">
          <span className="font-mono text-[11px] font-semibold text-slate-400">
            {selectedCount}/{totalCount}
          </span>
          <button
            type="button"
            title={
              activeFilters.includes(keyword.id)
                ? 'Remove from Active Filters'
                : 'Add to Active Filters'
            }
            onClick={(e) => {
              e.stopPropagation()
              onToggleFilter(keyword.id)
            }}
            className={[
              'rounded border px-1.5 py-0.5 text-[10px] font-semibold transition',
              activeFilters.includes(keyword.id)
                ? 'border-amber-400/70 bg-amber-500/20 text-amber-200'
                : 'border-slate-700/80 bg-slate-800/70 text-slate-400 hover:border-slate-500 hover:text-slate-200',
            ].join(' ')}
          >
            {activeFilters.includes(keyword.id) ? 'Filtered' : 'Filter'}
          </button>
          <span className="text-xs text-slate-400">{expanded ? '▾' : '▸'}</span>
        </div>
      </div>

      {/* Expandable Dropdown: Exact Selected Node Names Grouped by Always-On / Active Trigger / Reactive Trigger */}
      {expanded && (
        <div className="space-y-2 border-t border-slate-800/80 bg-[#080B12] px-3 py-2.5">
          {statDetail && (
            <div className="text-[11px] text-amber-200/90">{statDetail}</div>
          )}

          {BUCKET_META.map(({ key, label }) => {
            const group = groupedNodes[key]
            if (group.length === 0) return null
            return (
              <div key={key} className="space-y-1">
                <div className="text-[10px] font-bold tracking-wider text-slate-400 uppercase">
                  {label} ({group.length})
                </div>
                <div className="flex flex-wrap gap-1.5">
                  {group.map((contrib) => (
                    <NodeChipButton
                      key={`${keyword.id}-${contrib.node.id}`}
                      contrib={contrib}
                      isSelected={selectedNodeId === contrib.node.id}
                      onHoverNode={onHoverNode}
                      onSelectNode={onSelectNode}
                    />
                  ))}
                </div>
              </div>
            )
          })}

          {/* Lua caveats on this keyword (e.g. Auto-Chastise cost-reduction bug, Sanctification burning keyword) */}
          {keyword.caveats.length > 0 && (
            <div className="space-y-1 border-t border-slate-800/80 pt-1.5 text-[11px] text-amber-300/85">
              {keyword.caveats.map((c, idx) => (
                <div key={idx}>• {c}</div>
              ))}
            </div>
          )}
        </div>
      )}
    </div>
  )
}

export function BuildSummaryPanel({
  pickedIds,
  selectedNodeId,
  activeFilters,
  onToggleFilter,
  onHoverKeyword,
  onHoverNode,
  onSelectNode,
}: BuildSummaryPanelProps) {
  const [expandedPills, setExpandedPills] = useState<Record<string, boolean>>({})
  const summary = useMemo(() => aggregateBuildSummary(pickedIds), [pickedIds])
  const actSlots = useMemo(() => getActOfFaithSlots(pickedIds), [pickedIds])

  const toggleExpand = (keywordId: string) => {
    setExpandedPills((prev) => ({ ...prev, [keywordId]: !prev[keywordId] }))
  }

  return (
    <section className="space-y-3 rounded-xl border border-slate-800/90 bg-[#101622]/90 p-3.5">
      {/* Header + Innate Stirring Rhetoric Badge */}
      <div className="flex flex-wrap items-center justify-between gap-2">
        <div>
          <h2 className="text-xs font-bold tracking-wider text-slate-100 uppercase">
            Selected Build Summary
          </h2>
          <p className="text-[11px] text-slate-400">
            Innate Aura: <strong className="text-amber-200">Stirring Rhetoric</strong>{' '}
            (+1 Map-Wide Wound · 20% HP HoT)
          </p>
        </div>

        {(actSlots.primaryF !== null || actSlots.secondaryG !== null) && (
          <div className="flex flex-wrap gap-1.5 text-[11px]">
            {actSlots.primaryF !== null && (
              <button
                type="button"
                onMouseEnter={() => onHoverNode(actSlots.primaryF)}
                onMouseLeave={() => onHoverNode(null)}
                onClick={() => {
                  if (actSlots.primaryF !== null) onSelectNode(actSlots.primaryF)
                }}
                className="rounded border border-amber-400/50 bg-amber-500/15 px-2 py-0.5 font-semibold text-amber-200 hover:bg-amber-500/25"
              >
                F: {NODE_BY_ID[actSlots.primaryF].name}
              </button>
            )}
            {actSlots.secondaryG !== null && (
              <button
                type="button"
                onMouseEnter={() => onHoverNode(actSlots.secondaryG)}
                onMouseLeave={() => onHoverNode(null)}
                onClick={() => {
                  if (actSlots.secondaryG !== null) onSelectNode(actSlots.secondaryG)
                }}
                className="rounded border border-amber-400/40 bg-amber-500/10 px-2 py-0.5 font-semibold text-amber-200 hover:bg-amber-500/20"
              >
                G: {NODE_BY_ID[actSlots.secondaryG].name}
              </button>
            )}
          </div>
        )}
      </div>

      {pickedIds.length === 0 ? (
        <div className="rounded-lg border border-dashed border-slate-700/80 bg-[#0A0E16] p-3 text-xs text-slate-400">
          Allocate nodes on the skill tree (<strong>Double-Click</strong> any reachable
          node, or <strong>Left-Click</strong> a node and press{' '}
          <strong className="text-amber-200">+ Add to Build</strong>) to populate live
          True Multiplicative Max stats, Trigger/Effect pills, and grouped node
          dropdowns.
        </div>
      ) : (
        <>
          {/* 1. Selected Build Effect Pills (True Multiplicative Max + Base + Conditional) */}
          {summary.effects.length > 0 && (
            <div className="space-y-1.5">
              <div className="text-[10px] font-bold tracking-wider text-slate-400 uppercase">
                Active &amp; Reactive Effects in Build ({summary.effects.length}) —
                Click Row to Expand Nodes
              </div>
              <div className="space-y-1.5">
                {summary.effects.map((item) => (
                  <ExpandableBuildPillCard
                    key={item.keyword.id}
                    item={item}
                    expanded={Boolean(expandedPills[item.keyword.id])}
                    onToggleExpand={() => toggleExpand(item.keyword.id)}
                    selectedNodeId={selectedNodeId}
                    activeFilters={activeFilters}
                    onToggleFilter={onToggleFilter}
                    onHoverKeyword={onHoverKeyword}
                    onHoverNode={onHoverNode}
                    onSelectNode={onSelectNode}
                  />
                ))}
              </div>
            </div>
          )}

          {/* 2. Selected Build Trigger Pills */}
          {summary.triggers.length > 0 && (
            <div className="space-y-1.5 pt-1">
              <div className="text-[10px] font-bold tracking-wider text-slate-400 uppercase">
                Triggers Used in Build ({summary.triggers.length}) — Click Row to
                Expand Nodes
              </div>
              <div className="space-y-1.5">
                {summary.triggers.map((item) => (
                  <ExpandableBuildPillCard
                    key={item.keyword.id}
                    item={item}
                    expanded={Boolean(expandedPills[item.keyword.id])}
                    onToggleExpand={() => toggleExpand(item.keyword.id)}
                    selectedNodeId={selectedNodeId}
                    activeFilters={activeFilters}
                    onToggleFilter={onToggleFilter}
                    onHoverKeyword={onHoverKeyword}
                    onHoverNode={onHoverNode}
                    onSelectNode={onSelectNode}
                  />
                ))}
              </div>
            </div>
          )}
        </>
      )}

      {/* 3. Clickable Build List (0–30 Selected Nodes) with Color-Matched Text & Full Tree Continuity */}
      <div className="border-t border-slate-800/90 pt-2.5">
        <div className="mb-1.5 flex items-center justify-between">
          <span className="text-[11px] font-bold tracking-wider text-slate-300 uppercase">
            Build List ({pickedIds.length} / {VAULT.meta.pointBudget})
          </span>
          {pickedIds.length > 0 && (
            <span className="text-[10px] text-slate-500">
              Hover to highlight synergy · Click to open tooltip
            </span>
          )}
        </div>

        {pickedIds.length === 0 ? (
          <span className="text-xs text-slate-500 italic">0 nodes selected.</span>
        ) : (
          <div className="flex flex-wrap gap-1.5">
            {pickedIds.map((id) => {
              const node = NODE_BY_ID[id]
              const isSelected = selectedNodeId === id
              return (
                <button
                  key={id}
                  type="button"
                  onMouseEnter={() => onHoverNode(id)}
                  onMouseLeave={() => onHoverNode(null)}
                  onClick={() => onSelectNode(id)}
                  style={{ color: getNodeAccentColor(node) }}
                  className={[
                    'rounded-md border px-2 py-0.5 text-xs font-semibold transition',
                    isSelected
                      ? 'border-amber-400 bg-amber-500/15'
                      : 'border-slate-700/85 bg-[#090D15] hover:border-amber-400/60 hover:bg-slate-900',
                  ].join(' ')}
                >
                  {node.name}
                </button>
              )
            })}
          </div>
        )}
      </div>
    </section>
  )
}
