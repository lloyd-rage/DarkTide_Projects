import { KEYWORD_BY_ID, NODE_BY_ID, QUADRANT_ORDER } from '../design/taxonomy'
import { VAULT, type KeywordDefinition, type VaultNode } from '../types/vault'

export type TriggerGroupingBucket = 'always_on' | 'active_trigger' | 'reactive_trigger'

export interface BuildNodeContribution {
  node: VaultNode
  bucket: TriggerGroupingBucket
  /** Specific trigger keyword IDs on this node that activate this keyword */
  triggerIds: string[]
  /** Specific effect keyword IDs on this node paired with this trigger */
  effectIds: string[]
  /** Deduplicated stat contribution from this node (`null` if qualitative) */
  value: number | null
  unit: string | null
  kind: 'base' | 'conditional' | null
  conditionSummary: string
}

export interface BuildKeywordSummary {
  keyword: KeywordDefinition
  selectedCount: number
  totalCount: number
  /** Concise formatted stat badge on the pill row, e.g. "79.8% Mult. Max (10% Base + 77.5% Cond.)" */
  statBadge: string | null
  /** Detailed breakdown subtitle shown inside expanded dropdown */
  statDetail: string | null
  groupedNodes: {
    always_on: BuildNodeContribution[]
    active_trigger: BuildNodeContribution[]
    reactive_trigger: BuildNodeContribution[]
  }
}

function round1(n: number): string {
  const r = Math.round(n * 10) / 10
  return Number.isInteger(r) ? `${r}` : r.toFixed(1)
}

/**
 * Formats multiplicative DR / TDR (`1 - Π(1 - x_i)`) and additive (`Base + Conditional`) effect stats
 * across all currently allocated nodes (`0..30`).
 *
 * Special Darktide Patch 1.14.1 engine nuances handled faithfully:
 *   - Stage 1 `all_dr` & Stage 2 `tdr`: True Multiplicative Max `1 - Π(1 - v/100)` across separate nodes!
 *     (Note: Empowerment Through Repetition adds a second multiplicative 0.85x TDR factor on top of Sainted Reliquae.)
 *   - `sanctification`: Hard engine cap is `20` stacks on an enemy (`templates.holy` `max_stacks_cap = 20`),
 *     so we display both per-cast/source sum and the `20`-stack engine cap when applicable.
 *   - Mixed units (e.g. `faith_economy` having `+50` flat Faith cap nodes AND `+%` Faith Regen / Cost nodes,
 *     or `toughness_replenish` having `%` restores and `Icon of Purity` `+10` flat ticks): cleanly formats
 *     primary `%` totals alongside flat bonuses so apples and oranges are never blindly added together!
 */
function computeEffectStatStrings(
  kw: KeywordDefinition,
  contribs: BuildNodeContribution[],
): { statBadge: string | null; statDetail: string | null } {
  const withVal = contribs.filter((c) => c.value !== null && c.value > 0)
  if (withVal.length === 0) {
    return { statBadge: null, statDetail: null }
  }

  // 1. Stage-1 All-DR & Stage-2 Toughness DR -> True Multiplicative Max: 1 - Π(1 - x)
  if (kw.stackMode === 'multiplicative') {
    const pctItems = withVal.filter((c) => c.unit === '%')
    if (pctItems.length === 0) return { statBadge: null, statDetail: null }

    let multProduct = 1
    let baseProd = 1
    let condProd = 1

    for (const item of pctItems) {
      const frac = Math.min(0.95, Math.max(0, (item.value ?? 0) / 100))
      multProduct *= 1 - frac
      if (item.kind === 'base') {
        baseProd *= 1 - frac
      } else {
        condProd *= 1 - frac
      }
    }

    const trueMaxPct = (1 - multProduct) * 100
    const basePct = (1 - baseProd) * 100
    const condPct = (1 - condProd) * 100

    const parts: string[] = []
    if (basePct > 0) parts.push(`${round1(basePct)}% Base`)
    if (condPct > 0) parts.push(`${round1(condPct)}% Cond.`)

    return {
      statBadge: `${round1(trueMaxPct)}% Max (${parts.join(' · ')})`,
      statDetail: `True Multiplicative Max 1 − Π(1 − x): ${round1(trueMaxPct)}% (${parts.join(' × ')})`,
    }
  }

  // 2. Additive / Unit-Partitioned Effects (`%`, `flat`, `stacks`, `s`)
  const byUnit = new Map<string, { base: number; cond: number }>()
  for (const item of withVal) {
    const u = item.unit ?? ''
    const entry = byUnit.get(u) ?? { base: 0, cond: 0 }
    if (item.kind === 'base') {
      entry.base += item.value ?? 0
    } else {
      entry.cond += item.value ?? 0
    }
    byUnit.set(u, entry)
  }

  const badgeSegments: string[] = []
  const detailSegments: string[] = []

  // Percent stats first
  const pct = byUnit.get('%')
  if (pct) {
    const total = pct.base + pct.cond
    if (pct.base > 0 && pct.cond > 0) {
      badgeSegments.push(`+${round1(total)}% Max (${round1(pct.base)}% Base + ${round1(pct.cond)}% Cond.)`)
      detailSegments.push(`+${round1(total)}% Total (+${round1(pct.base)}% Always-On Base + ${round1(pct.cond)}% Conditional)`)
    } else if (pct.base > 0) {
      badgeSegments.push(`+${round1(pct.base)}% Base`)
      detailSegments.push(`+${round1(pct.base)}% Always-On Base`)
    } else {
      badgeSegments.push(`+${round1(pct.cond)}% Cond.`)
      detailSegments.push(`+${round1(pct.cond)}% Conditional Max`)
    }
  }

  // Stacks (e.g. Sanctification, Burn, Bleed)
  const stacks = byUnit.get('stacks')
  if (stacks) {
    const total = stacks.base + stacks.cond
    if (kw.id === 'sanctification') {
      const capped = Math.min(20, total)
      badgeSegments.push(
        total > 20 ? `${round1(capped)} Stacks Cap (${round1(total)} raw)` : `Up to ${round1(total)} Stacks`,
      )
      detailSegments.push(`Applies up to ${round1(total)} stacks across sources (engine cap: 20 stacks = 20s)`)
    } else {
      badgeSegments.push(`Up to ${round1(total)} Stacks`)
      detailSegments.push(`Up to ${round1(total)} Stacks`)
    }
  }

  // Flat values (+50/+100 Faith, +100 Yellow Toughness, +100/+25 Gilded Health, 75 Hit Cap, +1 Wound, +1 Dodge)
  const flat = byUnit.get('flat')
  if (flat) {
    const total = flat.base + flat.cond
    if (kw.id === 'hit_cap_absorb') {
      badgeSegments.push(`≤${round1(total)} HP Hit Cap`)
      detailSegments.push(`Stage-4 Per-Hit Health Damage Cap: ≤${round1(total)} HP`)
    } else {
      badgeSegments.push(`+${round1(total)} Flat`)
      detailSegments.push(`+${round1(total)} Flat (${round1(flat.base)} Base + ${round1(flat.cond)} Cond.)`)
    }
  }

  // Duration seconds (`s`) if no other numeric unit was present
  const secs = byUnit.get('s')
  if (secs && badgeSegments.length === 0) {
    const total = secs.base + secs.cond
    badgeSegments.push(`${round1(total)}s Window`)
    detailSegments.push(`${round1(total)}s Total Duration Window`)
  }

  return {
    statBadge: badgeSegments.length > 0 ? badgeSegments.join(' · ') : null,
    statDetail: detailSegments.length > 0 ? detailSegments.join(' · ') : null,
  }
}

/**
 * Classifies how a selected node activates a specific keyword into one of the 3 required dropdown groups:
 *   - `always_on`
 *   - `active_trigger`
 *   - `reactive_trigger`
 */
function classifyTriggerBucket(triggerIds: string[]): TriggerGroupingBucket {
  if (triggerIds.length === 1 && triggerIds[0] === 'always_on') {
    return 'always_on'
  }
  const hasActive = triggerIds.some(
    (tid) => KEYWORD_BY_ID[tid]?.quadrant === 'active_trigger',
  )
  if (hasActive) return 'active_trigger'
  if (triggerIds.includes('always_on') && triggerIds.length === 1) return 'always_on'
  return triggerIds.some((t) => t !== 'always_on') ? 'reactive_trigger' : 'always_on'
}

export interface AggregatedBuildSummary {
  effects: BuildKeywordSummary[]
  triggers: BuildKeywordSummary[]
}

/**
 * Aggregates all Trigger & Effect keywords present across the user's allocated `pickedIds` (`0..30`).
 * Powers the "Selected Build Pills (Unified Max-Stat + Trigger Dropdowns)" section in UX_UI_SSOT §2.
 */
export function aggregateBuildSummary(pickedIds: readonly number[]): AggregatedBuildSummary {
  const pickedNodes = pickedIds
    .map((id) => NODE_BY_ID[id])
    .filter((n): n is VaultNode => Boolean(n && n.id !== 0))

  const effects: BuildKeywordSummary[] = []
  const triggers: BuildKeywordSummary[] = []

  // Keep consistent quadrant order (`active_effect`, `reactive_effect`, `active_trigger`, `reactive_trigger`)
  const orderedKeywords = QUADRANT_ORDER.flatMap((q) =>
    VAULT.keywords.filter((k) => k.quadrant === q),
  )

  for (const kw of orderedKeywords) {
    const matchingNodes = pickedNodes.filter((n) =>
      kw.side === 'effect'
        ? n.effects.includes(kw.id)
        : n.triggers.includes(kw.id),
    )

    if (matchingNodes.length === 0) continue

    const contribs: BuildNodeContribution[] = matchingNodes.map((node) => {
      if (kw.side === 'effect') {
        const relPairs = node.pairs.filter((p) => p.effect === kw.id)
        const trigIds = Array.from(new Set(relPairs.map((p) => p.trigger)))
        const effStat = node.effectStats[kw.id] ?? null
        const bucket = classifyTriggerBucket(trigIds)
        return {
          node,
          bucket,
          triggerIds: trigIds,
          effectIds: [kw.id],
          value: effStat ? effStat.value : null,
          unit: effStat ? effStat.unit : null,
          kind: effStat ? effStat.kind : null,
          conditionSummary: relPairs.map((p) => p.condition).join(' / '),
        }
      } else {
        // Trigger pill summary: list which effects this node produces from this trigger
        const relPairs = node.pairs.filter((p) => p.trigger === kw.id)
        const effIds = Array.from(new Set(relPairs.map((p) => p.effect)))
        const bucket = classifyTriggerBucket([kw.id])
        return {
          node,
          bucket,
          triggerIds: [kw.id],
          effectIds: effIds,
          value: null,
          unit: null,
          kind: null,
          conditionSummary: relPairs.map((p) => p.condition).join(' / '),
        }
      }
    })

    const groupedNodes = {
      always_on: contribs.filter((c) => c.bucket === 'always_on'),
      active_trigger: contribs.filter((c) => c.bucket === 'active_trigger'),
      reactive_trigger: contribs.filter((c) => c.bucket === 'reactive_trigger'),
    }

    const { statBadge, statDetail } =
      kw.side === 'effect'
        ? computeEffectStatStrings(kw, contribs)
        : { statBadge: null, statDetail: null }

    const summary: BuildKeywordSummary = {
      keyword: kw,
      selectedCount: matchingNodes.length,
      totalCount: kw.nodes.length,
      statBadge,
      statDetail,
      groupedNodes,
    }

    if (kw.side === 'effect') {
      effects.push(summary)
    } else {
      triggers.push(summary)
    }
  }

  return { effects, triggers }
}
