import vaultJson from '../data/dauntless_vault.json'

export type QuadrantId =
  | 'active_trigger'
  | 'reactive_trigger'
  | 'active_effect'
  | 'reactive_effect'

export type MaterialFinish =
  | 'metallic'
  | 'pastel_gloss'
  | 'neon_glow'
  | 'candy_sparkle'

export type KeywordSide = 'trigger' | 'effect'

export type NodeType =
  | 'start'
  | 'ability_choice'
  | 'ability_choice_modifier'
  | 'default'
  | 'keystone'
  | 'keystone_modifier'

export type BranchRegion = 'root' | 'upper' | 'left' | 'middle' | 'right'

export interface QuadrantMeta {
  label: string
  finish: MaterialFinish
  side: KeywordSide
  desc: string
}

export interface KeywordDefinition {
  id: string
  label: string
  quadrant: QuadrantId
  finish: MaterialFinish
  side: KeywordSide
  material: string
  hex: string
  definition: string
  caveats: string[]
  nodes: number[]
  linkedEffects?: Record<string, number[]>
  linkedTriggers?: Record<string, number[]>
  stackMode?: 'multiplicative' | 'additive'
  feeds?: string[]
  fedBy?: string[]
}

export interface StatDelta {
  value: number
  unit: string | null
  kind: 'base' | 'conditional'
}

export interface TriggerEffectPair {
  trigger: string
  effect: string
  condition: string
  statDelta: StatDelta | null
}

export interface NodeAlert {
  level: 'bug' | 'hidden' | 'note'
  text: string
}

export interface NodeCodexRef {
  source: string
  md: string
}

export interface VaultNode {
  id: number
  talent: string | null
  name: string
  type: NodeType
  branch: BranchRegion
  icon: string | null
  x: number
  y: number
  nx: number
  ny: number
  desc: string
  parents: number[]
  children: number[]
  neighbors: number[]
  exclusiveGroup: string | null
  requirements: {
    min_points_spent: number
    children_unlock_points: number
    all_parents_chosen: boolean
  }
  cost: number
  faithCost: number | null
  triggers: string[]
  effects: string[]
  pairs: TriggerEffectPair[]
  effectStats: Record<string, StatDelta>
  alerts: NodeAlert[]
  codex: NodeCodexRef | null
  synergyOut: number[]
  synergy: number[]
}

export interface VaultSchema {
  meta: {
    archetype: string
    patch: string
    treeVersion: number
    pointBudget: number
    maxActsOfFaith: number
    nodeCount: number
    edgeCount: number
    bounds: { minX: number; maxX: number; minY: number; maxY: number }
    innateAura: { name: string; desc: string }
    baseStats: {
      health: number
      toughness: number
      stamina: number
      faith: number
      faithRegen: number
      wounds: number
    }
  }
  quadrants: Record<QuadrantId, QuadrantMeta>
  keywords: KeywordDefinition[]
  nodes: VaultNode[]
  edges: [number, number][]
  exclusiveGroups: Record<string, { max: number; nodes: number[] }>
}

export const VAULT = vaultJson as unknown as VaultSchema
