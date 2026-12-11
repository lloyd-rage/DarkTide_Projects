import { NODE_BY_ID } from '../design/taxonomy'
import { VAULT, type VaultNode } from '../types/vault'

export const ROOT_NODE_ID = 0
/** Neural Whip hardcodes `target_slot = "slot_combat_ability"` (`F`) in Lua */
export const NEURAL_WHIP_NODE_ID = 1

export type NodeAllocationReason =
  | 'root'
  | 'allocated'
  | 'removable_blocked_disconnect'
  | 'available'
  | 'budget_cap'
  | 'exclusive_locked'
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
}

export interface BuildState {
  /** Ordered list of allocated non-root node IDs (`0..30`). Preserves selection order for `F` vs `G` Act slots! */
  pickedIds: number[]
}

export const EMPTY_BUILD: BuildState = { pickedIds: [] }

export function getPointsSpent(state: BuildState): number {
  let total = 0
  for (const id of state.pickedIds) {
    const n = NODE_BY_ID[id]
    if (n && n.id !== ROOT_NODE_ID) total += n.cost
  }
  return total
}

/**
 * Resolves Primary (`F`) and Secondary (`G`) Act-of-Faith bindings from ordered selection history.
 * Codex rule (`03_left_branch_sainted_reliquae.md` §3):
 *   - Neural Whip (`id = 1`) hardcodes `slot_combat_ability` (`F`).
 *   - Otherwise, the 1st allocated Act of Faith binds to `F` (Attack Mode) and the 2nd binds to `G` (Defence Mode).
 */
export function getActOfFaithSlots(pickedIds: readonly number[]): {
  primaryF: number | null
  secondaryG: number | null
  slotByNodeId: Record<number, 'F' | 'G'>
} {
  const acts = pickedIds.filter((id) => NODE_BY_ID[id]?.type === 'ability_choice')
  const slotByNodeId: Record<number, 'F' | 'G'> = {}
  if (acts.length === 0) {
    return { primaryF: null, secondaryG: null, slotByNodeId }
  }

  if (acts.length === 1) {
    slotByNodeId[acts[0]] = 'F'
    return { primaryF: acts[0], secondaryG: null, slotByNodeId }
  }

  // Two Acts selected: Neural Whip always claims F if present
  if (acts[1] === NEURAL_WHIP_NODE_ID) {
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
 * Returns true if `node` has its parent satisfaction rule met given `activeSet` (which includes `ROOT_NODE_ID`).
 * Uses directed `node.parents` from `dauntless_tree.lua` so Keystone Modifiers stay strictly gated behind their Keystone!
 */
function hasSatisfiedParent(node: VaultNode, activeSet: ReadonlySet<number>): boolean {
  if (node.id === ROOT_NODE_ID) return true
  if (node.parents.length === 0) return false
  if (node.requirements.all_parents_chosen) {
    return node.parents.every((pid) => activeSet.has(pid))
  }
  return node.parents.some((pid) => activeSet.has(pid))
}

/**
 * Directed forward BFS from Root (`0`) along `parent -> child` edges where `child` is in `candidateSet`
 * and `hasSatisfiedParent(child, visited)` holds.
 * Verifies that every allocated node remains legally rooted via directed Darktide unlock rules.
 */
export function isAllocatedGraphValid(pickedIds: readonly number[]): boolean {
  const target = new Set<number>([ROOT_NODE_ID, ...pickedIds])
  const reached = new Set<number>([ROOT_NODE_ID])

  // Fixed-point expansion (handles `all_parents_chosen` cleanly if ever true, plus cyclic sibling pairs)
  let progressed = true
  while (progressed) {
    progressed = false
    for (const id of target) {
      if (reached.has(id)) continue
      const node = NODE_BY_ID[id]
      if (node && hasSatisfiedParent(node, reached)) {
        reached.add(id)
        progressed = true
      }
    }
  }

  return reached.size === target.size
}

/**
 * Checks whether `node` is locked out by an `exclusiveGroup` (`ability_choice` max 2, or 1-of-N groups).
 */
export function isLockedByExclusiveGroup(
  node: VaultNode,
  pickedSet: ReadonlySet<number>,
): { locked: boolean; isActCap: boolean } {
  const groupName = node.exclusiveGroup
  if (!groupName) return { locked: false, isActCap: false }

  const group = VAULT.exclusiveGroups[groupName]
  if (!group) return { locked: false, isActCap: false }

  if (pickedSet.has(node.id)) return { locked: false, isActCap: false }

  let activeInGroup = 0
  for (const memberId of group.nodes) {
    if (pickedSet.has(memberId)) activeInGroup++
  }

  if (activeInGroup >= group.max) {
    return {
      locked: true,
      isActCap: groupName === 'ability_choice',
    }
  }
  return { locked: false, isActCap: false }
}

/**
 * Evaluates every one of the 102 nodes against the current `BuildState`:
 *   - 30-point budget cap
 *   - Directed parent unlock from Root (`0`)
 *   - `min_points_spent` check
 *   - `exclusiveGroup` locks (max 2 Acts of Faith, max 1 Keystone, 4 modifier lock pairs)
 *   - Safe removal check (cannot un-allocate a bridge/parent node if doing so orphans downstream nodes)
 */
export function evaluateTree(state: BuildState): Record<number, NodeEvaluation> {
  const pickedSet = new Set<number>(state.pickedIds)
  const activeWithRoot = new Set<number>([ROOT_NODE_ID, ...state.pickedIds])
  const pointsSpent = getPointsSpent(state)
  const budgetRemaining = VAULT.meta.pointBudget - pointsSpent
  const { slotByNodeId } = getActOfFaithSlots(state.pickedIds)

  const out: Record<number, NodeEvaluation> = {}

  for (const node of VAULT.nodes) {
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
      const removable = isAllocatedGraphValid(remaining)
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

    const { locked, isActCap } = isLockedByExclusiveGroup(node, pickedSet)
    const parentReady = hasSatisfiedParent(node, activeWithRoot)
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
): { next: BuildState; changed: boolean; message?: string } {
  if (nodeId === ROOT_NODE_ID) {
    return { next: state, changed: false, message: 'Root node is always active.' }
  }

  const evals = evaluateTree(state)
  const ev = evals[nodeId]
  const node = NODE_BY_ID[nodeId]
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
    const msgByReason: Record<NodeAllocationReason, string> = {
      root: 'Root node is always active.',
      allocated: 'Already in build.',
      removable_blocked_disconnect: 'Required by downstream nodes.',
      available: '',
      budget_cap: `30 / ${VAULT.meta.pointBudget} points spent — remove a node first.`,
      act_cap_locked: `Max ${VAULT.meta.maxActsOfFaith} Acts of Faith allowed — unpick an Act first.`,
      exclusive_locked: `Locked by mutually exclusive choice in "${node.exclusiveGroup}".`,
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
export function getNodeSynergyPartners(nodeId: number): Set<number> {
  const node = NODE_BY_ID[nodeId]
  if (!node) return new Set<number>()
  if (node.id === ROOT_NODE_ID) return new Set<number>([ROOT_NODE_ID])

  const set = new Set<number>([nodeId, ...node.synergy])
  // Also include nodes sharing a non-Always-On Trigger or sharing any Effect bucket
  const myTrigs = new Set(node.triggers.filter((t) => t !== 'always_on'))
  const myEffs = new Set(node.effects)

  for (const other of VAULT.nodes) {
    if (other.id === ROOT_NODE_ID || other.id === nodeId) continue
    const sharesTrig = other.triggers.some((t) => myTrigs.has(t))
    const sharesEff = other.effects.some((e) => myEffs.has(e))
    if (sharesTrig || sharesEff) {
      set.add(other.id)
    }
  }
  return set
}
