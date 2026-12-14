import {
  CLASS_BY_ID,
  CLASS_ID_BY_CODEC_INDEX,
  DEFAULT_CLASS_ID,
} from '../data/classRegistry'
import { DAUNTLESS_TAXONOMY, type VaultTaxonomy } from '../design/taxonomy'
import { VAULT, type ClassId, type VaultData } from '../types/vault'
import {
  EMPTY_BUILD,
  ROOT_NODE_ID,
  isAllocatedGraphValid,
  isLockedByExclusiveGroup,
  isLockedByIncompatibleTalent,
  type BuildState,
} from './treeRules'

const HASH_PREFIX = '#build='
/** Legacy `v1` codec: `[1, ...pickedIds]` — always decodes as Sisters Novitiate (`dauntless`). */
export const CODEC_VERSION_V1 = 1
/** Multi-class `v2` codec: `[2, classIndex, ...pickedIds]` — preserves class + exact selection order. */
export const CODEC_VERSION_V2 = 2

export interface DecodedHashPayload {
  version: 1 | 2
  classId: ClassId
  rawPickedIds: number[]
}

function bytesToBase64Url(bytes: Uint8Array): string {
  let binary = ''
  for (let i = 0; i < bytes.length; i++) {
    binary += String.fromCharCode(bytes[i])
  }
  return btoa(binary)
    .replace(/\+/g, '-')
    .replace(/\//g, '_')
    .replace(/=+$/, '')
}

function base64UrlToBytes(b64url: string): Uint8Array | null {
  try {
    const padded =
      b64url.replace(/-/g, '+').replace(/_/g, '/') +
      '==='.slice((b64url.length + 3) % 4)
    const binary = atob(padded)
    const out = new Uint8Array(binary.length)
    for (let i = 0; i < binary.length; i++) {
      out[i] = binary.charCodeAt(i)
    }
    return out
  } catch {
    return null
  }
}

/**
 * Encodes a `BuildState` into a compact URL-safe `#build=<base64url>` hash string (`v2` format),
 * encoding `[2, classIndex, ...orderedPickedIds]` so both class identity and `F`/`G` Act slot order survive sharing.
 * Returns `""` for an empty build.
 */
export function encodeBuildToHash(
  state: BuildState,
  vault: VaultData = VAULT,
  taxonomy?: VaultTaxonomy,
): string {
  if (state.pickedIds.length === 0) return ''

  const nodeById =
    taxonomy?.nodeById ??
    (vault === VAULT
      ? DAUNTLESS_TAXONOMY.nodeById
      : Object.fromEntries(vault.nodes.map((n) => [n.id, n])))

  const cleanIds = state.pickedIds.filter(
    (id) => id > ROOT_NODE_ID && id <= 255 && Boolean(nodeById[id]),
  )
  if (cleanIds.length === 0) return ''

  const classEntry = CLASS_BY_ID[vault.meta.archetype]
  const classIndex = classEntry ? classEntry.codecIndex : 0

  const bytes = new Uint8Array(2 + cleanIds.length)
  bytes[0] = CODEC_VERSION_V2
  bytes[1] = classIndex
  for (let i = 0; i < cleanIds.length; i++) {
    bytes[2 + i] = cleanIds[i]
  }

  return `${HASH_PREFIX}${bytesToBase64Url(bytes)}`
}

/**
 * Decodes the raw class ID and ordered node ID list from a `#build=<base64url>` hash
 * without requiring the target class's `VaultData` to be loaded yet.
 * Supports both `v1` (Sisters Novitiate back-compat) and `v2` (multi-class).
 */
export function decodeHashPayload(hash: string): DecodedHashPayload | null {
  if (!hash || !hash.startsWith(HASH_PREFIX)) return null
  const token = hash.slice(HASH_PREFIX.length).trim()
  if (!token) {
    return { version: 2, classId: DEFAULT_CLASS_ID, rawPickedIds: [] }
  }

  const bytes = base64UrlToBytes(token)
  if (!bytes || bytes.length < 1) return null

  const version = bytes[0]
  if (version === CODEC_VERSION_V1) {
    const rawPickedIds: number[] = []
    for (let i = 1; i < bytes.length; i++) {
      rawPickedIds.push(bytes[i])
    }
    return { version: 1, classId: 'dauntless', rawPickedIds }
  }

  if (version === CODEC_VERSION_V2) {
    if (bytes.length < 2) return null
    const classId = CLASS_ID_BY_CODEC_INDEX[bytes[1]]
    if (!classId) return null
    const rawPickedIds: number[] = []
    for (let i = 2; i < bytes.length; i++) {
      rawPickedIds.push(bytes[i])
    }
    return { version: 2, classId, rawPickedIds }
  }

  return null
}

/**
 * Validates raw decoded node IDs against a specific class's `VaultData` and Darktide tree rules:
 *   - Valid non-root node IDs, deduplicated while preserving selection order
 *   - Total cost `<= vault.meta.pointBudget`
 *   - No `exclusiveGroup` violations
 *   - Valid directed reachability from Root (`0`)
 */
export function validateDecodedBuild(
  rawPickedIds: readonly number[],
  vault: VaultData,
  taxonomy?: VaultTaxonomy,
): BuildState | null {
  if (rawPickedIds.length === 0) return EMPTY_BUILD

  const nodeById =
    taxonomy?.nodeById ??
    (vault === VAULT
      ? DAUNTLESS_TAXONOMY.nodeById
      : Object.fromEntries(vault.nodes.map((n) => [n.id, n])))

  const pickedIds: number[] = []
  const pickedSet = new Set<number>()
  let points = 0

  for (const id of rawPickedIds) {
    const node = nodeById[id]
    if (!node || id === ROOT_NODE_ID || pickedSet.has(id)) continue

    if (points + node.cost > vault.meta.pointBudget) return null
    const { locked } = isLockedByExclusiveGroup(node, pickedSet, vault)
    if (locked) return null
    const incompatible = isLockedByIncompatibleTalent(node, pickedSet, vault, taxonomy)
    if (incompatible.locked) return null

    pickedIds.push(id)
    pickedSet.add(id)
    points += node.cost
  }

  if (!isAllocatedGraphValid(pickedIds, vault, taxonomy)) {
    return null
  }

  return { pickedIds }
}

/**
 * Safely decodes and validates a `#build=<base64url>` hash (`v1` or `v2`) against `vault`.
 * Returns `null` if the hash is malformed, violates tree rules, or targets a different class than `vault`.
 */
export function decodeBuildFromHash(
  hash: string,
  vault: VaultData = VAULT,
  taxonomy?: VaultTaxonomy,
): BuildState | null {
  const payload = decodeHashPayload(hash)
  if (!payload) return null
  if (payload.rawPickedIds.length === 0) return EMPTY_BUILD
  if (payload.classId !== vault.meta.archetype) return null
  return validateDecodedBuild(payload.rawPickedIds, vault, taxonomy)
}
