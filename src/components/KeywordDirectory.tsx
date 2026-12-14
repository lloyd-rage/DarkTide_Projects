import { useState } from 'react'
import {
  FINISH_BADGE_LABELS,
  QUADRANT_ORDER,
  getNodeAccentColor,
  type VaultTaxonomy,
} from '../design/taxonomy'
import type { KeywordDefinition, VaultData } from '../types/vault'
import { KeywordPill } from './KeywordPill'

export interface KeywordDirectoryProps {
  vault: VaultData
  taxonomy: VaultTaxonomy
  searchQuery: string
  pickedSet: ReadonlySet<number>
  activeFilters: readonly string[]
  selectedNodeId: number | null
  onToggleFilter: (keywordId: string) => void
  onHoverKeyword: (keywordId: string | null) => void
  onHoverNode: (nodeId: number | null) => void
  onSelectNode: (nodeId: number) => void
}

function BidirectionalKeywordInspector({
  taxonomy,
  kw,
  pickedSet,
  activeFilters,
  selectedNodeId,
  onToggleFilter,
  onHoverKeyword,
  onHoverNode,
  onSelectNode,
  onClose,
}: {
  taxonomy: VaultTaxonomy
  kw: KeywordDefinition
  pickedSet: ReadonlySet<number>
  activeFilters: readonly string[]
  selectedNodeId: number | null
  onToggleFilter: (keywordId: string) => void
  onHoverKeyword: (keywordId: string | null) => void
  onHoverNode: (nodeId: number | null) => void
  onSelectNode: (nodeId: number) => void
  onClose: () => void
}) {
  const partnerMap =
    kw.side === 'trigger' ? kw.linkedEffects ?? {} : kw.linkedTriggers ?? {}
  const partnerIds = Object.keys(partnerMap)

  return (
    <div className="mt-2.5 space-y-2 rounded-lg border border-amber-500/35 bg-[#090D15] p-3">
      <div className="flex items-start justify-between gap-2">
        <div className="space-y-1">
          <div className="flex flex-wrap items-center gap-2">
            <KeywordPill
              keywordId={kw.id}
              taxonomy={taxonomy}
              size="xs"
              active={activeFilters.includes(kw.id)}
              onClick={onToggleFilter}
              onHoverChange={onHoverKeyword}
            />
            <span className="text-[11px] font-medium text-slate-400">
              {kw.material} · {kw.nodes.length} Nodes
            </span>
          </div>
          <p className="text-xs text-slate-300">{kw.definition}</p>
        </div>

        <button
          type="button"
          onClick={onClose}
          className="rounded px-1.5 py-0.5 text-xs text-slate-400 hover:bg-slate-800 hover:text-white"
          title="Close keyword details"
        >
          ×
        </button>
      </div>

      {/* Bidirectional Trigger <-> Effect Completeness */}
      <div className="space-y-1">
        <div className="text-[10px] font-bold tracking-wider text-slate-400 uppercase">
          {kw.side === 'trigger'
            ? `Effects Produced By "${kw.label}" (${partnerIds.length}):`
            : `Triggers That Fire "${kw.label}" (${partnerIds.length}):`}
        </div>
        <div className="flex flex-wrap gap-1.5">
          {partnerIds.map((pid) => {
            const pkw = taxonomy.keywordById[pid]
            if (!pkw) return null
            const nodeIds = partnerMap[pid] ?? []
            return (
              <KeywordPill
                key={pid}
                keywordId={pid}
                taxonomy={taxonomy}
                size="xs"
                countText={`${nodeIds.length}`}
                active={activeFilters.includes(pid)}
                onClick={onToggleFilter}
                onHoverChange={onHoverKeyword}
              />
            )
          })}
        </div>
      </div>

      {/* All Tree Nodes Carrying This Keyword (Click to pin Tooltip, Hover to light tree) */}
      <div className="space-y-1">
        <div className="text-[10px] font-bold tracking-wider text-slate-400 uppercase">
          All Talents With &ldquo;{kw.label}&rdquo; ({kw.nodes.length}):
        </div>
        <div className="flex flex-wrap gap-1.5">
          {kw.nodes.map((nid) => {
            const node = taxonomy.nodeById[nid]
            if (!node) return null
            const inBuild = pickedSet.has(nid)
            const isSelected = selectedNodeId === nid
            return (
              <button
                key={nid}
                type="button"
                onMouseEnter={() => onHoverNode(nid)}
                onMouseLeave={() => onHoverNode(null)}
                onClick={() => onSelectNode(nid)}
                style={{ color: getNodeAccentColor(node, taxonomy) }}
                className={[
                  'rounded border px-2 py-0.5 text-[11px] font-semibold transition',
                  isSelected
                    ? 'border-amber-400 bg-amber-500/15'
                    : inBuild
                      ? 'border-emerald-400/50 bg-emerald-950/25'
                      : 'border-slate-700/80 bg-[#0D131E] hover:border-amber-400/50',
                ].join(' ')}
              >
                {inBuild ? '✓ ' : ''}
                {node.name}
              </button>
            )
          })}
        </div>
      </div>

      {/* Lua Caveats */}
      {kw.caveats.length > 0 && (
        <div className="space-y-1 rounded border border-amber-500/30 bg-amber-950/25 px-2.5 py-1.5 text-[11px] text-amber-200">
          {kw.caveats.map((c, idx) => (
            <div key={idx}>⚠ {c}</div>
          ))}
        </div>
      )}
    </div>
  )
}

export function KeywordDirectory({
  vault,
  taxonomy,
  searchQuery,
  pickedSet,
  activeFilters,
  selectedNodeId,
  onToggleFilter,
  onHoverKeyword,
  onHoverNode,
  onSelectNode,
}: KeywordDirectoryProps) {
  const [directoryOpen, setDirectoryOpen] = useState(true)
  const [openQuadrants, setOpenQuadrants] = useState<Record<string, boolean>>({
    active_trigger: true,
    reactive_trigger: true,
    active_effect: true,
    reactive_effect: true,
  })
  const [inspectedKeywordId, setInspectedKeywordId] = useState<string | null>(null)

  const toggleQuadrant = (qid: string) => {
    setOpenQuadrants((prev) => ({ ...prev, [qid]: !prev[qid] }))
  }

  return (
    <section className="rounded-xl border border-slate-800/90 bg-[#101622]/90">
      <button
        type="button"
        onClick={() => setDirectoryOpen((v) => !v)}
        className="flex w-full items-center justify-between gap-2 px-3.5 py-3 text-left transition hover:bg-slate-800/30"
      >
        <div>
          <h2 className="text-xs font-bold tracking-wider text-slate-100 uppercase">
            Keyword Directory ({vault.keywords.length})
          </h2>
          <p className="mt-0.5 text-xs text-slate-400">
            Hover to highlight · Click pill to filter · <strong>ⓘ</strong> to inspect nodes
          </p>
        </div>
        <span className="text-xs text-slate-400">{directoryOpen ? '▾' : '▸'}</span>
      </button>

      {directoryOpen && (
        <div className="space-y-2.5 border-t border-slate-800/80 p-3">
          {QUADRANT_ORDER.map((qid) => {
            const qMeta = vault.quadrants[qid]
            const isOpen = openQuadrants[qid] ?? true
            const list = taxonomy.keywordsByQuadrant[qid].filter((kw) => {
              if (!searchQuery.trim()) return true
              const q = searchQuery.toLowerCase()
              return (
                kw.label.toLowerCase().includes(q) ||
                kw.material.toLowerCase().includes(q) ||
                kw.definition.toLowerCase().includes(q)
              )
            })

            const inspectedInThisQuadrant = list.find(
              (kw) => kw.id === inspectedKeywordId,
            )

            return (
              <div
                key={qid}
                className="rounded-lg border border-slate-800/90 bg-[#0B1019]/90"
              >
                <button
                  type="button"
                  onClick={() => toggleQuadrant(qid)}
                  className="flex w-full items-center justify-between gap-2 px-3 py-2.5 text-left transition hover:bg-slate-800/25"
                >
                  <div className="min-w-0">
                    <div className="flex flex-wrap items-center gap-2">
                      <h3 className="text-xs font-bold tracking-wider text-slate-100 uppercase">
                        {qMeta.label}
                      </h3>
                      <span className="rounded bg-slate-800/90 px-1.5 py-0.5 text-[10px] font-semibold tracking-wide text-amber-300/90 uppercase">
                        {FINISH_BADGE_LABELS[qMeta.finish]}
                      </span>
                    </div>
                    <p className="mt-0.5 text-xs text-slate-400">{qMeta.desc}</p>
                  </div>
                  <span className="shrink-0 text-xs text-slate-400">
                    {isOpen ? '▾' : '▸'}
                  </span>
                </button>

                {isOpen && (
                  <div className="border-t border-slate-800/75 px-3 py-2.5">
                    <div className="flex flex-wrap gap-2">
                      {list.map((kw) => {
                        const selectedCount = kw.nodes.reduce(
                          (acc, nid) => acc + (pickedSet.has(nid) ? 1 : 0),
                          0,
                        )
                        const isInspected = inspectedKeywordId === kw.id
                        return (
                          <div key={kw.id} className="inline-flex items-center gap-0.5">
                            <KeywordPill
                              keywordId={kw.id}
                              taxonomy={taxonomy}
                              size="sm"
                              countText={`${selectedCount}/${kw.nodes.length}`}
                              active={activeFilters.includes(kw.id)}
                              onClick={onToggleFilter}
                              onHoverChange={onHoverKeyword}
                            />
                            <button
                              type="button"
                              title={`Inspect bidirectional links & nodes for ${kw.label}`}
                              onMouseEnter={() => onHoverKeyword(kw.id)}
                              onMouseLeave={() => onHoverKeyword(null)}
                              onClick={() =>
                                setInspectedKeywordId((prev) =>
                                  prev === kw.id ? null : kw.id,
                                )
                              }
                              className={[
                                'inline-flex h-6 w-6 items-center justify-center rounded-full text-xs transition',
                                isInspected
                                  ? 'bg-amber-500/30 text-amber-200'
                                  : 'text-slate-400 hover:bg-slate-800 hover:text-slate-100',
                              ].join(' ')}
                            >
                              ⓘ
                            </button>
                          </div>
                        )
                      })}

                      {list.length === 0 && (
                        <span className="text-xs text-slate-500">
                          No matching keywords in this quadrant.
                        </span>
                      )}
                    </div>

                    {inspectedInThisQuadrant && (
                      <BidirectionalKeywordInspector
                        taxonomy={taxonomy}
                        kw={inspectedInThisQuadrant}
                        pickedSet={pickedSet}
                        activeFilters={activeFilters}
                        selectedNodeId={selectedNodeId}
                        onToggleFilter={onToggleFilter}
                        onHoverKeyword={onHoverKeyword}
                        onHoverNode={onHoverNode}
                        onSelectNode={onSelectNode}
                        onClose={() => setInspectedKeywordId(null)}
                      />
                    )}
                  </div>
                )}
              </div>
            )
          })}
        </div>
      )}
    </section>
  )
}
