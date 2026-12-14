import { DAUNTLESS_TAXONOMY, type VaultTaxonomy } from '../design/taxonomy'
import { VAULT, type VaultData, type VaultNode } from '../types/vault'

export const ROOT_NODE_ID = 0
/** Neural Whip hardcodes `target_slot = "slot_combat_ability"` (`F`) in Lua (Sisters Novitiate only) */
export const NEURAL_WHIP_NODE_ID = 1

export type NodeAllocationReason =
  | 'root'
  | 'allocated'
  | 'removable_blocked_disconnect'
  | 'available'
  | 'budget_cap'
  | 'exclusive_locked'
  | 'incompatible_locked'
  | 'act_cap_locked'
  | 'min_points_locked'
  | 'unreachable'

export interface NodeEvaluation {
  id: number
  allocated: boolean
  canAllocate: boolean
  canRemove: boolean
  lockedByExclusive: boolean
  reason: NodeAllocationReason
  /** Present on allocated Acts of Faith: `'F'` (Primary / Attack Mode) or `'G'` (Secondary / Defence Mode) */
  actSlot?: 'F' | 'G'
  /** Conflicting allocated talent name when `reason === 'incompatible_locked'` (e.g. Arbites Lone Wolf vs Cyber-Mastiff) */
  incompatibleWith?: string
}

export interface BuildState {
  /** Ordered list of allocated non-root node IDs (`0..30`). Preserves selection order for `F` vs `G` Act slots! */
  pickedIds: number[]
}

export interface EquippedLoadoutChoices {
  tactical: number | null
  aura: number | null
  ability: number | null
  /** First equipped keystone node ID (convenience for single-keystone classes) */
  keystone: number | null
  /** All equipped `type === 'keystone'` node IDs (supports non-exclusive keystone nodes on Zealot/Arbites) */
  keystones: number[]
}

export const EMPTY_BUILD: BuildState = { pickedIds: [] }

const nodeMapCache = new WeakMap<VaultData, Record<number, VaultNode>>()

function getNodeMap(vault: VaultData, taxonomy?: VaultTaxonomy): Record<number, VaultNode> {
  if (taxonomy) return taxonomy.nodeById
  if (vault === VAULT) return DAUNTLESS_TAXONOMY.nodeById
  let cached = nodeMapCache.get(vault)
  if (!cached) {
    cached = Object.fromEntries(vault.nodes.map((n) => [n.id, n]))
    nodeMapCache.set(vault, cached)
  }
  return cached
}

function usesActsOfFaith(vault: VaultData): boolean {
  return vault.meta.archetype === 'dauntless' || Boolean(vault.meta.maxActsOfFaith)
}

export function getPointsSpent(
  state: BuildState,
  vault: VaultData = VAULT,
  taxonomy?: VaultTaxonomy,
): number {
  const nodeById = getNodeMap(vault, taxonomy)
  let total = 0
  for (const id of state.pickedIds) {
    const n = nodeById[id]
    if (n && n.id !== ROOT_NODE_ID) total += n.cost
  }
  return total
}

/**
 * Resolves Primary (`F`) and Secondary (`G`) Act-of-Faith bindings from ordered selection history.
 * Only active on Sisters Novitiate (`dauntless` / vaults defining `maxActsOfFaith`).
 * Codex rule (`03_left_branch_sainted_reliquae.md` §3):
 *   - Neural Whip (`id = 1`) hardcodes `slot_combat_ability` (`F`).
 *   - Otherwise, the 1st allocated Act of Faith binds to `F` (Attack Mode) and the 2nd binds to `G` (Defence Mode).
 */
export function getActOfFaithSlots(
  pickedIds: readonly number[],
  vault: VaultData = VAULT,
  taxonomy?: VaultTaxonomy,
): {
  primaryF: number | null
  secondaryG: number | null
  slotByNodeId: Record<number, 'F' | 'G'>
} {
  const slotByNodeId: Record<number, 'F' | 'G'> = {}
  if (!usesActsOfFaith(vault)) {
    return { primaryF: null, secondaryG: null, slotByNodeId }
  }

  const nodeById = getNodeMap(vault, taxonomy)
  const acts = pickedIds.filter((id) => nodeById[id]?.type === 'ability_choice')
  if (acts.length === 0) {
    return { primaryF: null, secondaryG: null, slotByNodeId }
  }

  if (acts.length === 1) {
    slotByNodeId[acts[0]] = 'F'
    return { primaryF: acts[0], secondaryG: null, slotByNodeId }
  }

  // Two Acts selected: Neural Whip always claims F if present (Sisters Novitiate)
  if (vault.meta.archetype === 'dauntless' && acts[1] === NEURAL_WHIP_NODE_ID) {
    slotByNodeId[NEURAL_WHIP_NODE_ID] = 'F'
    slotByNodeId[acts[0]] = 'G'
    return {
      primaryF: NEURAL_WHIP_NODE_ID,
      secondaryG: acts[0],
      slotByNodeId,
    }
  }

  slotByNodeId[acts[0]] = 'F'
  slotByNodeId[acts[1]] = 'G'
  return { primaryF: acts[0], secondaryG: acts[1], slotByNodeId }
}

/**
 * Returns equipped Blitz (`tactical`), Coherency `aura`, Combat `ability`, and `keystone` choices
 * for standard classes.
 */
export function getEquippedLoadoutChoices(
  vault: VaultData,
  pickedIds: readonly number[],
  taxonomy?: VaultTaxonomy,
): EquippedLoadoutChoices {
  const nodeById = getNodeMap(vault, taxonomy)
  let tactical: number | null = null
  let aura: number | null = null
  let ability: number | null = null
  const keystones: number[] = []

  for (const id of pickedIds) {
    const node = nodeById[id]
    if (!node) continue
    switch (node.type) {
      case 'tactical':
        if (tactical === null) tactical = id
        break
      case 'aura':
        if (aura === null) aura = id
        break
      case 'ability':
        if (ability === null) ability = id
        break
      case 'keystone':
        keystones.push(id)
        break
    }
  }

  return {
    tactical,
    aura,
    ability,
    keystone: keystones[0] ?? null,
    keystones,
  }
}

/**
 * Checks whether an allocated parent node satisfies its own `children_unlock_points` requirement
 * so its directed children can be unlocked.
 */
function isParentUnlockingChildren(
  parentId: number,
  activeSet: ReadonlySet<number>,
  nodeById: Record<number, VaultNode>,
): boolean {
  if (!activeSet.has(parentId)) return false
  if (parentId === ROOT_NODE_ID) return true
  const parent = nodeById[parentId]
  if (!parent) return false
  const requiredPts = parent.requirements.children_unlock_points
  if (requiredPts > 0 && parent.cost < requiredPts) return false
  return true
}

/**
 * Returns true if `node` has its parent satisfaction rule met given `activeSet` (which includes `ROOT_NODE_ID`).
 * Uses directed `node.parents` from `<archetype>_tree.lua` so Keystone Modifiers stay strictly gated behind their Keystone!
 */
function hasSatisfiedParent(
  node: VaultNode,
  activeSet: ReadonlySet<number>,
  nodeById: Record<number, VaultNode>,
): boolean {
  if (node.id === ROOT_NODE_ID) return true
  if (node.parents.length === 0) return false
  if (node.requirements.all_parents_chosen) {
    return node.parents.every((pid) => isParentUnlockingChildren(pid, activeSet, nodeById))
  }
  return node.parents.some((pid) => isParentUnlockingChildren(pid, activeSet, nodeById))
}

/**
 * Directed forward fixed-point expansion from Root (`0`) along `parent -> child` edges where `child`
 * is in `target`, `hasSatisfiedParent(child, reached)` holds, and `reachedPoints >= child.requirements.min_points_spent`.
 * Because `cost >= 0`, both parent satisfaction and `reachedPoints` are monotone in `reached` (confluent least fixed point),
 * verifying that every allocated node remains legally constructible from Root under Darktide unlock rules.
 */
export function isAllocatedGraphValid(
  pickedIds: readonly number[],
  vault: VaultData = VAULT,
  taxonomy?: VaultTaxonomy,
): boolean {
  const nodeById = getNodeMap(vault, taxonomy)
  const target = new Set<number>([ROOT_NODE_ID, ...pickedIds])
  const reached = new Set<number>([ROOT_NODE_ID])
  let reachedPoints = 0

  // Fixed-point expansion (handles `all_parents_chosen`, `min_points_spent`, diamond edges, & cyclic sibling pairs)
  let progressed = true
  while (progressed) {
    progressed = false
    for (const id of target) {
      if (reached.has(id)) continue
      const node = nodeById[id]
      if (
        node &&
        hasSatisfiedParent(node, reached, nodeById) &&
        reachedPoints >= node.requirements.min_points_spent
      ) {
        reached.add(id)
        reachedPoints += node.cost
        progressed = true
      }
    }
  }

  return reached.size === target.size
}

function getIncompatibleTalentKeys(node: VaultNode): readonly string[] {
  const raw = node.requirements.incompatible_talent
  if (!raw) return []
  return typeof raw === 'string' ? [raw] : raw
}

/**
 * Checks bidirectional `requirements.incompatible_talent` locks (e.g. Arbites `adamant_disable_companion`
 * "Lone Wolf" vs the 13 Cyber-Mastiff companion talents).
 */
export function isLockedByIncompatibleTalent(
  node: VaultNode,
  pickedSet: ReadonlySet<number>,
  vault: VaultData = VAULT,
  taxonomy?: VaultTaxonomy,
): { locked: boolean; conflictingNode: VaultNode | null } {
  if (pickedSet.has(node.id) || pickedSet.size === 0) {
    return { locked: false, conflictingNode: null }
  }

  const nodeById = getNodeMap(vault, taxonomy)
  const myIncompatible = getIncompatibleTalentKeys(node)

  for (const pickedId of pickedSet) {
    const pickedNode = nodeById[pickedId]
    if (!pickedNode) continue
    if (pickedNode.talent && myIncompatible.includes(pickedNode.talent)) {
      return { locked: true, conflictingNode: pickedNode }
    }
    if (node.talent && getIncompatibleTalentKeys(pickedNode).includes(node.talent)) {
      return { locked: true, conflictingNode: pickedNode }
    }
  }

  return { locked: false, conflictingNode: null }
}

/**
 * Checks whether `node` is locked out by an `exclusiveGroup` (`ability_choice` max 2, or 1-of-N groups).
 */
export function isLockedByExclusiveGroup(
  node: VaultNode,
  pickedSet: ReadonlySet<number>,
  vault: VaultData = VAULT,
): { locked: boolean; isActCap: boolean } {
  const groupName = node.exclusiveGroup
  if (!groupName) return { locked: false, isActCap: false }

  const group = vault.exclusiveGroups[groupName]
  if (!group) return { locked: false, isActCap: false }

  if (pickedSet.has(node.id)) return { locked: false, isActCap: false }

  let activeInGroup = 0
  for (const memberId of group.nodes) {
    if (pickedSet.has(memberId)) activeInGroup++
  }

  if (activeInGroup >= group.max) {
    return {
      locked: true,
      isActCap: usesActsOfFaith(vault) && groupName === 'ability_choice',
    }
  }
  return { locked: false, isActCap: false }
}

/**
 * Evaluates every node in `vault.nodes` against the current `BuildState`:
 *   - Point budget cap (`vault.meta.pointBudget`, typically 30)
 *   - Directed parent unlock from Root (`0`) including `children_unlock_points` & `all_parents_chosen`
 *   - `min_points_spent` check
 *   - `exclusiveGroup` locks (max 2 Acts of Faith on Sisters, 1-of-N Blitz/Aura/Ability/Keystone/modifier groups)
 *   - Safe removal check (cannot un-allocate a bridge/parent node if doing so orphans downstream nodes)
 */
export function evaluateTree(
  state: BuildState,
  vault: VaultData = VAULT,
  taxonomy?: VaultTaxonomy,
): Record<number, NodeEvaluation> {
  const nodeById = getNodeMap(vault, taxonomy)
  const pickedSet = new Set<number>(state.pickedIds)
  const activeWithRoot = new Set<number>([ROOT_NODE_ID, ...state.pickedIds])
  const pointsSpent = getPointsSpent(state, vault, taxonomy)
  const budgetRemaining = vault.meta.pointBudget - pointsSpent
  const { slotByNodeId } = getActOfFaithSlots(state.pickedIds, vault, taxonomy)

  const out: Record<number, NodeEvaluation> = {}

  for (const node of vault.nodes) {
    if (node.id === ROOT_NODE_ID) {
      out[node.id] = {
        id: node.id,
        allocated: true,
        canAllocate: false,
        canRemove: false,
        lockedByExclusive: false,
        reason: 'root',
      }
      continue
    }

    if (pickedSet.has(node.id)) {
      const remaining = state.pickedIds.filter((id) => id !== node.id)
      const removable = isAllocatedGraphValid(remaining, vault, taxonomy)
      out[node.id] = {
        id: node.id,
        allocated: true,
        canAllocate: false,
        canRemove: removable,
        lockedByExclusive: false,
        reason: removable ? 'allocated' : 'removable_blocked_disconnect',
        actSlot: slotByNodeId[node.id],
      }
      continue
    }

    const { locked, isActCap } = isLockedByExclusiveGroup(node, pickedSet, vault)
    const incompatible = isLockedByIncompatibleTalent(node, pickedSet, vault, taxonomy)
    const parentReady = hasSatisfiedParent(node, activeWithRoot, nodeById)
    const minPtsReady = pointsSpent >= node.requirements.min_points_spent
    const hasBudget = budgetRemaining >= node.cost

    if (locked) {
      out[node.id] = {
        id: node.id,
        allocated: false,
        canAllocate: false,
        canRemove: false,
        lockedByExclusive: true,
        reason: isActCap ? 'act_cap_locked' : 'exclusive_locked',
      }
      continue
    }

    if (incompatible.locked) {
      out[node.id] = {
        id: node.id,
        allocated: false,
        canAllocate: false,
        canRemove: false,
        lockedByExclusive: true,
        reason: 'incompatible_locked',
        incompatibleWith: incompatible.conflictingNode?.name,
      }
      continue
    }

    if (!parentReady) {
      out[node.id] = {
        id: node.id,
        allocated: false,
        canAllocate: false,
        canRemove: false,
        lockedByExclusive: false,
        reason: 'unreachable',
      }
      continue
    }

    if (!minPtsReady) {
      out[node.id] = {
        id: node.id,
        allocated: false,
        canAllocate: false,
        canRemove: false,
        lockedByExclusive: false,
        reason: 'min_points_locked',
      }
      continue
    }

    if (!hasBudget) {
      out[node.id] = {
        id: node.id,
        allocated: false,
        canAllocate: false,
        canRemove: false,
        lockedByExclusive: false,
        reason: 'budget_cap',
      }
      continue
    }

    out[node.id] = {
      id: node.id,
      allocated: false,
      canAllocate: true,
      canRemove: false,
      lockedByExclusive: false,
      reason: 'available',
    }
  }

  return out
}

/**
 * Pure reducer helper for toggling a node in the build (`Double-Click` on tree or `+ Add / Remove` in Tooltip).
 */
export function toggleNodeInBuild(
  state: BuildState,
  nodeId: number,
  vault: VaultData = VAULT,
  taxonomy?: VaultTaxonomy,
): { next: BuildState; changed: boolean; message?: string } {
  if (nodeId === ROOT_NODE_ID) {
    return { next: state, changed: false, message: 'Root node is always active.' }
  }

  const nodeById = getNodeMap(vault, taxonomy)
  const evals = evaluateTree(state, vault, taxonomy)
  const ev = evals[nodeId]
  const node = nodeById[nodeId]
  if (!ev || !node) return { next: state, changed: false }

  if (ev.allocated) {
    if (!ev.canRemove) {
      return {
        next: state,
        changed: false,
        message: `Cannot remove ${node.name}: downstream nodes depend on it.`,
      }
    }
    return {
      next: { pickedIds: state.pickedIds.filter((id) => id !== nodeId) },
      changed: true,
    }
  }

  if (!ev.canAllocate) {
    const budget = vault.meta.pointBudget
    const maxActs = vault.meta.maxActsOfFaith ?? 2
    const msgByReason: Record<NodeAllocationReason, string> = {
      root: 'Root node is always active.',
      allocated: 'Already in build.',
      removable_blocked_disconnect: 'Required by downstream nodes.',
      available: '',
      budget_cap: `${budget} / ${budget} points spent — remove a node first.`,
      act_cap_locked: `Max ${maxActs} Acts of Faith allowed — unpick an Act first.`,
      exclusive_locked: `Locked by mutually exclusive choice in "${node.exclusiveGroup}".`,
      incompatible_locked: `Locked: incompatible with "${ev.incompatibleWith ?? 'allocated talent'}".`,
      min_points_locked: `Requires ${node.requirements.min_points_spent} points spent.`,
      unreachable: 'Allocate a connected parent node first.',
    }
    return {
      next: state,
      changed: false,
      message: msgByReason[ev.reason],
    }
  }

  return {
    next: { pickedIds: [...state.pickedIds, nodeId] },
    changed: true,
  }
}

/**
 * Computes which nodes belong to the "All Related Nodes" synergy highlight set when hovering `nodeId`
 * (UX_UI_SSOT §4 & §5: "Hovered node + all nodes connected via Trigger<->Effect synergy or shared bucket").
 */
export function getNodeSynergyPartners(
  nodeId: number,
  vault: VaultData = VAULT,
  taxonomy?: VaultTaxonomy,
): Set<number> {
  const nodeById = getNodeMap(vault, taxonomy)
  const node = nodeById[nodeId]
  if (!node) return new Set<number>()
  if (node.id === ROOT_NODE_ID) return new Set<number>([ROOT_NODE_ID])

  const set = new Set<number>([nodeId, ...node.synergy])
  // Also include nodes sharing a non-Always-On Trigger or sharing any Effect bucket
  const myTrigs = new Set(node.triggers.filter((t) => t !== 'always_on'))
  const myEffs = new Set(node.effects)

  for (const other of vault.nodes) {
    if (other.id === ROOT_NODE_ID || other.id === nodeId) continue
    const sharesTrig = other.triggers.some((t) => myTrigs.has(t))
    const sharesEff = other.effects.some((e) => myEffs.has(e))
    if (sharesTrig || sharesEff) {
      set.add(other.id)
    }
  }
  return set
}
