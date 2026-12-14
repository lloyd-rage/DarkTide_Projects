import { useState } from 'react'
import { getNodeAccentColor, type VaultTaxonomy } from '../design/taxonomy'
import { ROOT_NODE_ID, type NodeEvaluation } from '../engine/treeRules'
import type { VaultData, VaultNode } from '../types/vault'
import { KeywordPill } from './KeywordPill'

export interface DockedNodeTooltipProps {
  vault: VaultData
  taxonomy: VaultTaxonomy
  node: VaultNode | null
  evaluation: NodeEvaluation | null
  activeFilters: readonly string[]
  pickedSet: ReadonlySet<number>
  onToggleFilter: (keywordId: string) => void
  onHoverKeyword: (keywordId: string | null) => void
  onHoverNode: (nodeId: number | null) => void
  onSelectNode: (nodeId: number) => void
  onToggleAllocateNode: (nodeId: number) => void
  onClose: () => void
}

function getAllocationStatusLabel(
  ev: NodeEvaluation,
  node: VaultNode,
  vault: VaultData,
): string | null {
  switch (ev.reason) {
    case 'budget_cap':
      return `${vault.meta.pointBudget}/${vault.meta.pointBudget} points spent — remove a node first`
    case 'act_cap_locked':
      return `Max ${vault.meta.maxActsOfFaith ?? 2} Acts of Faith equipped`
    case 'exclusive_locked':
      return 'Locked by mutually exclusive choice'
    case 'incompatible_locked':
      return `Incompatible with ${ev.incompatibleWith ?? 'allocated talent'}`
    case 'unreachable':
      return 'Allocate a connected parent node first'
    case 'removable_blocked_disconnect':
      return 'Required by downstream allocated nodes'
    case 'min_points_locked':
      return `Requires ${node.requirements.min_points_spent} points spent`
    default:
      return null
  }
}

function getNodeIncompatibleKeys(n: VaultNode): readonly string[] {
  const raw = n.requirements.incompatible_talent
  if (!raw) return []
  return typeof raw === 'string' ? [raw] : raw
}

export function DockedNodeTooltip({
  vault,
  taxonomy,
  node,
  evaluation,
  activeFilters,
  pickedSet,
  onToggleFilter,
  onHoverKeyword,
  onHoverNode,
  onSelectNode,
  onToggleAllocateNode,
  onClose,
}: DockedNodeTooltipProps) {
  const [showCodexDetails, setShowCodexDetails] = useState(false)

  // Collapses cleanly to 0px when no node is clicked open (UX_UI_SSOT §5)
  if (!node || !evaluation) {
    return null
  }

  const statusNote = getAllocationStatusLabel(evaluation, node, vault)
  const isRoot = node.id === ROOT_NODE_ID
  const baseStats = vault.meta.baseStats

  // Direct mutually exclusive 1-of-N sibling names if any
  const exclusiveSiblings =
    node.exclusiveGroup && (vault.exclusiveGroups[node.exclusiveGroup]?.max ?? 1) === 1
      ? (vault.exclusiveGroups[node.exclusiveGroup]?.nodes ?? [])
          .filter((id) => id !== node.id)
          .map((id) => taxonomy.nodeById[id]?.name)
          .filter(Boolean)
      : []

  // Bidirectional `incompatible_talent` counterparts (e.g. Arbites Lone Wolf <-> Cyber-Mastiff nodes)
  const myIncompatibleKeys = getNodeIncompatibleKeys(node)
  const incompatibleNames = vault.nodes
    .filter(
      (other) =>
        other.id !== node.id &&
        ((Boolean(other.talent) && myIncompatibleKeys.includes(other.talent!)) ||
          (Boolean(node.talent) && getNodeIncompatibleKeys(other).includes(node.talent!))),
    )
    .map((other) => other.name)
  const incompatibleLabel =
    incompatibleNames.length === 0
      ? null
      : incompatibleNames.length <= 3
        ? incompatibleNames.join(', ')
        : `${incompatibleNames.length} talents (e.g. ${incompatibleNames.slice(0, 2).join(', ')})`

  return (
    <section
      aria-label="Pinned Node Tooltip"
      className="max-h-[40vh] shrink-0 overflow-y-auto border-b border-amber-500/40 bg-gradient-to-b from-[#161D2B] to-[#0F141F] px-4 py-3 shadow-lg"
    >
      {/* Top Row: Node Name, Badges, + Add to Build / ✓ In Build (Remove), and Close × */}
      <div className="flex items-start justify-between gap-2.5">
        <div className="min-w-0">
          <div className="flex flex-wrap items-center gap-1.5">
            <h2
              className="text-sm font-bold tracking-wide"
              style={{ color: getNodeAccentColor(node, taxonomy) }}
            >
              {node.name}
            </h2>

            {node.faithCost !== null && (
              <span className="rounded border border-purple-400/45 bg-purple-500/15 px-1.5 py-0.5 text-[10px] font-bold text-purple-200">
                Cost: {node.faithCost} Faith
              </span>
            )}

            {evaluation.actSlot && (
              <span className="rounded border border-amber-400/60 bg-amber-500/20 px-1.5 py-0.5 text-[10px] font-extrabold text-amber-200">
                Slot {evaluation.actSlot}{' '}
                {evaluation.actSlot === 'F' ? '(Attack Mode)' : '(Defence Mode)'}
              </span>
            )}
          </div>

          <div className="mt-0.5 flex flex-wrap items-center gap-2 text-[11px] text-slate-400">
            <span className="capitalize">
              {node.type.replaceAll('_', ' ')} · {node.branch} branch
            </span>
            {exclusiveSiblings.length > 0 && (
              <span className="text-rose-300/90">
                · Exclusive with {exclusiveSiblings.join(', ')}
              </span>
            )}
            {incompatibleLabel && (
              <span className="text-rose-300/90">
                · Incompatible with {incompatibleLabel}
              </span>
            )}
            {statusNote && (
              <span className="text-amber-300/90">· {statusNote}</span>
            )}
          </div>
        </div>

        <div className="flex shrink-0 items-center gap-1.5">
          {!isRoot && (
            <button
              type="button"
              onClick={() => onToggleAllocateNode(node.id)}
              disabled={
                evaluation.allocated ? !evaluation.canRemove : !evaluation.canAllocate
              }
              className={[
                'rounded-md border px-2.5 py-1 text-xs font-semibold transition',
                evaluation.allocated
                  ? evaluation.canRemove
                    ? 'border-emerald-400/60 bg-emerald-500/20 text-emerald-100 hover:bg-emerald-500/30'
                    : 'cursor-not-allowed border-emerald-500/30 bg-emerald-950/30 text-emerald-300/60'
                  : evaluation.canAllocate
                    ? 'border-amber-400/70 bg-amber-500/20 text-amber-100 hover:bg-amber-500/30'
                    : 'cursor-not-allowed border-slate-700 bg-slate-800/60 text-slate-500',
              ].join(' ')}
            >
              {evaluation.allocated ? '✓ In Build (Remove)' : '+ Add to Build'}
            </button>
          )}
          <button
            type="button"
            onClick={onClose}
            className="inline-flex h-6 w-6 items-center justify-center rounded-md border border-slate-700/80 bg-slate-800/70 text-sm text-slate-300 hover:border-slate-500 hover:text-white"
            title="Close Tooltip (Esc)"
          >
            ×
          </button>
        </div>
      </div>

      {/* Root Node Special Innate Base Kit + Optional Innate Aura Summary */}
      {isRoot && (
        <div className="mt-2.5 space-y-1.5 rounded-lg border border-slate-700/80 bg-[#0B0F18] p-2.5 text-xs text-slate-300">
          {vault.meta.innateAura && (
            <>
              <div className="font-semibold text-amber-200">
                Innate Aura — {vault.meta.innateAura.name}
              </div>
              <p className="text-[11px] leading-relaxed text-slate-300">
                {vault.meta.innateAura.desc}
              </p>
            </>
          )}
          <div className="flex flex-wrap gap-2 pt-1 text-[11px] text-slate-400">
            <span>HP: {baseStats.health}</span>
            <span>· Toughness: {baseStats.toughness}</span>
            {baseStats.stamina !== undefined && (
              <span>· Stamina: {baseStats.stamina}</span>
            )}
            {baseStats.critChance !== undefined && (
              <span>· Crit Chance: {baseStats.critChance}%</span>
            )}
            {baseStats.faith !== undefined && (
              <span>
                · Faith: {baseStats.faith}
                {baseStats.faithRegen !== undefined ? ` (${baseStats.faithRegen}/s)` : ''}
              </span>
            )}
            <span>· Wounds: {baseStats.wounds}</span>
          </div>
        </div>
      )}

      {/* Official In-Game Tooltip Description (Shown First for Readability) */}
      {node.desc && (
        <p className="mt-2.5 rounded-lg border border-slate-800/70 bg-[#0A0E16]/80 px-3 py-2 text-[13px] leading-relaxed text-slate-200">
          {node.desc}
        </p>
      )}

      {/* Explicit Bidirectional `[Trigger Pill] -> [Effect Pill]` Pairs */}
      {node.pairs.length > 0 && (
        <div className="mt-2.5 space-y-1.5">
          <div className="text-[11px] font-bold tracking-wider text-slate-400 uppercase">
            Trigger → Effect
          </div>
          {node.pairs.map((pair, idx) => (
            <div
              key={`${pair.trigger}-${pair.effect}-${idx}`}
              className="flex flex-wrap items-center gap-1.5 rounded-lg border border-slate-800/90 bg-[#0B0F18]/90 px-2.5 py-1.5"
            >
              <KeywordPill
                keywordId={pair.trigger}
                taxonomy={taxonomy}
                size="xs"
                active={activeFilters.includes(pair.trigger)}
                onClick={onToggleFilter}
                onHoverChange={onHoverKeyword}
              />
              <span className="text-xs font-bold text-amber-300/80">→</span>
              <KeywordPill
                keywordId={pair.effect}
                taxonomy={taxonomy}
                size="xs"
                active={activeFilters.includes(pair.effect)}
                onClick={onToggleFilter}
                onHoverChange={onHoverKeyword}
              />
              <span className="text-xs leading-snug text-slate-200">
                {pair.condition}
              </span>
            </div>
          ))}
        </div>
      )}

      {/* Confirmed Lua Bugs, Undocumented Hidden Buffs & Engine Notes */}
      {node.alerts.length > 0 && (
        <div className="mt-2.5 space-y-1.5">
          {node.alerts.map((alert, idx) => {
            const isBug = alert.level === 'bug'
            const isHidden = alert.level === 'hidden'
            return (
              <div
                key={idx}
                className={[
                  'rounded-lg border px-2.5 py-1.5 text-[11px] leading-snug',
                  isBug
                    ? 'border-rose-500/45 bg-rose-950/35 text-rose-200'
                    : isHidden
                      ? 'border-emerald-500/45 bg-emerald-950/30 text-emerald-200'
                      : 'border-amber-500/40 bg-amber-950/30 text-amber-200',
                ].join(' ')}
              >
                <strong className="mr-1.5 uppercase">
                  {isBug
                    ? `⚠ Lua Bug (${vault.meta.patch}):`
                    : isHidden
                      ? '✦ Hidden Lua Buff:'
                      : 'ℹ Engine Note:'}
                </strong>
                <span>{alert.text}</span>
              </div>
            )
          })}
        </div>
      )}

      {/* Expandable Deep-Dive Lua Codex Mechanics & Connected Synergy Partners */}
      {!isRoot && (
        <div className="mt-2.5 flex flex-wrap items-center justify-between gap-2 border-t border-slate-800/80 pt-2">
          {node.codex && (
            <button
              type="button"
              onClick={() => setShowCodexDetails((v) => !v)}
              className="text-[11px] font-semibold text-amber-300/90 hover:text-amber-200"
            >
              {showCodexDetails
                ? `▾ Hide Patch ${vault.meta.patch} Lua Codex Truth`
                : `▸ Show Patch ${vault.meta.patch} Lua Codex Truth`}
            </button>
          )}

          {node.synergy.length > 0 && (
            <span className="text-[10px] text-slate-400">
              Synergizes with {node.synergy.length} tree nodes (hover node to light all)
            </span>
          )}
        </div>
      )}

      {showCodexDetails && node.codex && (
        <div className="mt-2 space-y-2 rounded-lg border border-slate-800 bg-[#080B11] p-2.5 text-[11px] leading-relaxed text-slate-300">
          <div className="flex items-center justify-between text-[10px] text-slate-500">
            <span>Lua Talent ID: {node.talent}</span>
            <span>Source: {node.codex.source}</span>
          </div>
          <pre className="font-sans text-[11px] leading-relaxed whitespace-pre-wrap text-slate-300">
            {node.codex.md}
          </pre>

          {/* Allocated synergy partners quick-jump */}
          {node.synergy.some((sid) => pickedSet.has(sid)) && (
            <div className="border-t border-slate-800 pt-1.5">
              <div className="mb-1 text-[10px] font-bold tracking-wider text-slate-400 uppercase">
                Synergy Partners In Your Build:
              </div>
              <div className="flex flex-wrap gap-1">
                {node.synergy
                  .filter((sid) => pickedSet.has(sid))
                  .map((sid) => {
                    const sn = taxonomy.nodeById[sid]
                    if (!sn) return null
                    return (
                      <button
                        key={sid}
                        type="button"
                        onMouseEnter={() => onHoverNode(sid)}
                        onMouseLeave={() => onHoverNode(null)}
                        onClick={() => onSelectNode(sid)}
                        style={{ color: getNodeAccentColor(sn, taxonomy) }}
                        className="rounded border border-slate-700/80 bg-slate-900/90 px-1.5 py-0.5 text-[11px] font-semibold hover:border-amber-400/60"
                      >
                        {sn.name}
                      </button>
                    )
                  })}
              </div>
            </div>
          )}
        </div>
      )}
    </section>
  )
}
