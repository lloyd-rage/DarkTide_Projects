import { useMemo, useState } from 'react'
import { getNodeAccentColor, type VaultTaxonomy } from '../design/taxonomy'
import { aggregateBuildByTrigger, type BuildTriggerRow } from '../engine/buildStats'
import {
  getActOfFaithSlots,
  getEquippedLoadoutChoices,
  getPointsSpent,
} from '../engine/treeRules'
import type { VaultData } from '../types/vault'
import { KeywordPill } from './KeywordPill'

export interface BuildSummaryPanelProps {
  vault: VaultData
  taxonomy: VaultTaxonomy
  pickedIds: readonly number[]
  selectedNodeId: number | null
  activeFilters: readonly string[]
  onHoverKeyword: (keywordId: string | null) => void
  onHoverNode: (nodeId: number | null) => void
  onSelectNode: (nodeId: number) => void
}

function TriggerSummaryRow({
  taxonomy,
  row,
  expanded,
  onToggleExpand,
  selectedNodeId,
  activeFilters,
  onHoverKeyword,
  onHoverNode,
  onSelectNode,
}: {
  taxonomy: VaultTaxonomy
  row: BuildTriggerRow
  expanded: boolean
  onToggleExpand: () => void
  selectedNodeId: number | null
  activeFilters: readonly string[]
  onHoverKeyword: (keywordId: string | null) => void
  onHoverNode: (nodeId: number | null) => void
  onSelectNode: (nodeId: number) => void
}) {
  const { trigger, effects, nodes } = row

  return (
    <div className="rounded-lg border border-slate-800/90 bg-[#0B1019]/95 transition hover:border-slate-700">
      <button
        type="button"
        onClick={onToggleExpand}
        className="flex w-full items-start justify-between gap-2 px-3 py-2.5 text-left"
      >
        <div className="flex min-w-0 flex-wrap items-center gap-1.5">
          <KeywordPill
            keywordId={trigger.id}
            taxonomy={taxonomy}
            size="sm"
            active={activeFilters.includes(trigger.id)}
            onHoverChange={onHoverKeyword}
          />
          {effects.length > 0 && (
            <>
              <span className="text-xs font-bold text-amber-300/80">→</span>
              {effects.map((eff) => (
                <KeywordPill
                  key={`${trigger.id}-${eff.keyword.id}`}
                  keywordId={eff.keyword.id}
                  taxonomy={taxonomy}
                  size="xs"
                  statText={eff.statText ?? undefined}
                  active={activeFilters.includes(eff.keyword.id)}
                  onHoverChange={onHoverKeyword}
                />
              ))}
            </>
          )}
        </div>

        <span className="mt-0.5 shrink-0 text-xs text-slate-400">
          {expanded ? '▾' : '▸'}
        </span>
      </button>

      {expanded && (
        <div className="space-y-2 border-t border-slate-800/80 bg-[#080B12] px-3 py-2.5">
          <div className="flex flex-wrap gap-1.5">
            {nodes.map(({ node, conditionSummary, statSuffix }) => {
              const isSelected = selectedNodeId === node.id
              return (
                <button
                  key={`${trigger.id}-${node.id}`}
                  type="button"
                  title={conditionSummary}
                  onMouseEnter={() => onHoverNode(node.id)}
                  onMouseLeave={() => onHoverNode(null)}
                  onClick={() => onSelectNode(node.id)}
                  style={{ color: getNodeAccentColor(node, taxonomy) }}
                  className={[
                    'rounded-md border px-2.5 py-1 text-left text-xs font-semibold transition',
                    isSelected
                      ? 'border-amber-400 bg-amber-500/15'
                      : 'border-slate-700/85 bg-[#0B1019] hover:border-amber-400/60 hover:bg-slate-900',
                  ].join(' ')}
                >
                  <span>{node.name}</span>
                  {statSuffix && (
                    <span className="ml-1.5 text-[11px] font-normal text-slate-300">
                      ({statSuffix})
                    </span>
                  )}
                </button>
              )
            })}
          </div>
        </div>
      )}
    </div>
  )
}

export function BuildSummaryPanel({
  vault,
  taxonomy,
  pickedIds,
  selectedNodeId,
  activeFilters,
  onHoverKeyword,
  onHoverNode,
  onSelectNode,
}: BuildSummaryPanelProps) {
  const [sectionOpen, setSectionOpen] = useState(true)
  const [nodesListOpen, setNodesListOpen] = useState(false)
  const [expandedTriggers, setExpandedTriggers] = useState<Record<string, boolean>>({})

  const triggerRows = useMemo(
    () => aggregateBuildByTrigger(vault, taxonomy, pickedIds),
    [vault, taxonomy, pickedIds],
  )
  const pointsSpent = useMemo(
    () => getPointsSpent({ pickedIds: [...pickedIds] }, vault, taxonomy),
    [pickedIds, vault, taxonomy],
  )
  const usesActs =
    vault.meta.archetype === 'dauntless' || Boolean(vault.meta.maxActsOfFaith)
  const actSlots = useMemo(
    () => getActOfFaithSlots(pickedIds, vault, taxonomy),
    [pickedIds, vault, taxonomy],
  )
  const loadoutChoices = useMemo(
    () => getEquippedLoadoutChoices(vault, pickedIds, taxonomy),
    [vault, pickedIds, taxonomy],
  )

  const hasStandardLoadoutChips =
    !usesActs &&
    (loadoutChoices.tactical !== null ||
      loadoutChoices.aura !== null ||
      loadoutChoices.ability !== null ||
      loadoutChoices.keystones.length > 0)

  const hasActChips =
    usesActs && (actSlots.primaryF !== null || actSlots.secondaryG !== null)

  const showTopStrip = Boolean(vault.meta.innateAura) || hasActChips || hasStandardLoadoutChips

  const toggleTriggerRow = (triggerId: string) => {
    setExpandedTriggers((prev) => ({ ...prev, [triggerId]: !prev[triggerId] }))
  }

  return (
    <section className="rounded-xl border border-slate-800/90 bg-[#101622]/90">
      {/* Collapsible Section Header */}
      <button
        type="button"
        onClick={() => setSectionOpen((v) => !v)}
        className="flex w-full items-center justify-between gap-2 px-3.5 py-3 text-left transition hover:bg-slate-800/30"
      >
        <div className="flex flex-wrap items-center gap-2">
          <h2 className="text-xs font-bold tracking-wider text-slate-100 uppercase">
            Build at a Glance
          </h2>
          <span className="rounded-full border border-amber-400/40 bg-amber-500/15 px-2 py-0.5 text-[11px] font-bold text-amber-200 tabular-nums">
            {pointsSpent} / {vault.meta.pointBudget}
          </span>
        </div>
        <span className="text-xs text-slate-400">{sectionOpen ? '▾' : '▸'}</span>
      </button>

      {sectionOpen && (
        <div className="space-y-3 border-t border-slate-800/80 px-3.5 pt-3 pb-3.5">
          {/* Innate Aura & Equipped Acts of Faith (Sisters) OR Standard Blitz / Aura / Ability / Keystone Chips */}
          {showTopStrip && (
            <div className="flex flex-wrap items-center justify-between gap-2 text-xs text-slate-300">
              {vault.meta.innateAura && (
                <span>
                  Innate:{' '}
                  <strong className="text-amber-200">
                    {vault.meta.innateAura.name}
                  </strong>
                  {vault.meta.archetype === 'dauntless' && ' (+1 Wound · 20% HP HoT)'}
                </span>
              )}

              {hasActChips && (
                <div className="flex flex-wrap gap-1.5">
                  {actSlots.primaryF !== null && taxonomy.nodeById[actSlots.primaryF] && (
                    <button
                      type="button"
                      onMouseEnter={() => onHoverNode(actSlots.primaryF)}
                      onMouseLeave={() => onHoverNode(null)}
                      onClick={() => {
                        if (actSlots.primaryF !== null) onSelectNode(actSlots.primaryF)
                      }}
                      className="rounded border border-amber-400/50 bg-amber-500/15 px-2 py-0.5 text-[11px] font-semibold text-amber-200 hover:bg-amber-500/25"
                    >
                      F: {taxonomy.nodeById[actSlots.primaryF].name}
                    </button>
                  )}
                  {actSlots.secondaryG !== null && taxonomy.nodeById[actSlots.secondaryG] && (
                    <button
                      type="button"
                      onMouseEnter={() => onHoverNode(actSlots.secondaryG)}
                      onMouseLeave={() => onHoverNode(null)}
                      onClick={() => {
                        if (actSlots.secondaryG !== null) onSelectNode(actSlots.secondaryG)
                      }}
                      className="rounded border border-amber-400/40 bg-amber-500/10 px-2 py-0.5 text-[11px] font-semibold text-amber-200 hover:bg-amber-500/20"
                    >
                      G: {taxonomy.nodeById[actSlots.secondaryG].name}
                    </button>
                  )}
                </div>
              )}

              {hasStandardLoadoutChips && (
                <div className="flex flex-wrap gap-1.5">
                  {loadoutChoices.tactical !== null && taxonomy.nodeById[loadoutChoices.tactical] && (
                    <button
                      type="button"
                      onMouseEnter={() => onHoverNode(loadoutChoices.tactical)}
                      onMouseLeave={() => onHoverNode(null)}
                      onClick={() => {
                        if (loadoutChoices.tactical !== null) onSelectNode(loadoutChoices.tactical)
                      }}
                      className="rounded border border-orange-400/50 bg-orange-500/15 px-2 py-0.5 text-[11px] font-semibold text-orange-200 hover:bg-orange-500/25"
                    >
                      Blitz: {taxonomy.nodeById[loadoutChoices.tactical].name}
                    </button>
                  )}
                  {loadoutChoices.aura !== null && taxonomy.nodeById[loadoutChoices.aura] && (
                    <button
                      type="button"
                      onMouseEnter={() => onHoverNode(loadoutChoices.aura)}
                      onMouseLeave={() => onHoverNode(null)}
                      onClick={() => {
                        if (loadoutChoices.aura !== null) onSelectNode(loadoutChoices.aura)
                      }}
                      className="rounded border border-teal-400/50 bg-teal-500/15 px-2 py-0.5 text-[11px] font-semibold text-teal-200 hover:bg-teal-500/25"
                    >
                      Aura: {taxonomy.nodeById[loadoutChoices.aura].name}
                    </button>
                  )}
                  {loadoutChoices.ability !== null && taxonomy.nodeById[loadoutChoices.ability] && (
                    <button
                      type="button"
                      onMouseEnter={() => onHoverNode(loadoutChoices.ability)}
                      onMouseLeave={() => onHoverNode(null)}
                      onClick={() => {
                        if (loadoutChoices.ability !== null) onSelectNode(loadoutChoices.ability)
                      }}
                      className="rounded border border-amber-400/50 bg-amber-500/15 px-2 py-0.5 text-[11px] font-semibold text-amber-200 hover:bg-amber-500/25"
                    >
                      Ability: {taxonomy.nodeById[loadoutChoices.ability].name}
                    </button>
                  )}
                  {loadoutChoices.keystones.map((kid) => {
                    const knode = taxonomy.nodeById[kid]
                    if (!knode) return null
                    return (
                      <button
                        key={kid}
                        type="button"
                        onMouseEnter={() => onHoverNode(kid)}
                        onMouseLeave={() => onHoverNode(null)}
                        onClick={() => onSelectNode(kid)}
                        className="rounded border border-purple-400/50 bg-purple-500/15 px-2 py-0.5 text-[11px] font-semibold text-purple-200 hover:bg-purple-500/25"
                      >
                        Keystone: {knode.name}
                      </button>
                    )
                  })}
                </div>
              )}
            </div>
          )}

          {pickedIds.length === 0 ? (
            <p className="rounded-lg border border-dashed border-slate-700/80 bg-[#0A0E16] px-3 py-2.5 text-xs leading-relaxed text-slate-300">
              Double-click (or right-click on PC) any reachable node on the tree, or
              load a <strong>Preset</strong>, to see your build&apos;s{' '}
              <span className="text-amber-200">Trigger → Effects</span> summary.
            </p>
          ) : (
            <>
              <div className="space-y-1.5">
                {triggerRows.map((row) => (
                  <TriggerSummaryRow
                    key={row.trigger.id}
                    taxonomy={taxonomy}
                    row={row}
                    expanded={Boolean(expandedTriggers[row.trigger.id])}
                    onToggleExpand={() => toggleTriggerRow(row.trigger.id)}
                    selectedNodeId={selectedNodeId}
                    activeFilters={activeFilters}
                    onHoverKeyword={onHoverKeyword}
                    onHoverNode={onHoverNode}
                    onSelectNode={onSelectNode}
                  />
                ))}
              </div>

              {/* Collapsible Allocated Node List */}
              <div className="border-t border-slate-800/80 pt-2">
                <button
                  type="button"
                  onClick={() => setNodesListOpen((v) => !v)}
                  className="flex w-full items-center justify-between py-1 text-left text-xs font-semibold text-slate-300 hover:text-white"
                >
                  <span>Selected Talents ({pickedIds.length})</span>
                  <span className="text-slate-400">{nodesListOpen ? '▾' : '▸'}</span>
                </button>

                {nodesListOpen && (
                  <div className="mt-2 flex flex-wrap gap-1.5">
                    {pickedIds.map((id) => {
                      const node = taxonomy.nodeById[id]
                      if (!node) return null
                      const isSelected = selectedNodeId === id
                      return (
                        <button
                          key={id}
                          type="button"
                          onMouseEnter={() => onHoverNode(id)}
                          onMouseLeave={() => onHoverNode(null)}
                          onClick={() => onSelectNode(id)}
                          style={{ color: getNodeAccentColor(node, taxonomy) }}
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
            </>
          )}
        </div>
      )}
    </section>
  )
}
