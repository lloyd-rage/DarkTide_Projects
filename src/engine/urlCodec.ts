import { NODE_BY_ID } from '../design/taxonomy'
import { VAULT } from '../types/vault'
import {
  EMPTY_BUILD,
  ROOT_NODE_ID,
  isAllocatedGraphValid,
  isLockedByExclusiveGroup,
  type BuildState,
} from './treeRules'

const HASH_PREFIX = '#build='
/** Codec version byte (`v1`) storing ordered node IDs (`1..101`) so `F` vs `G` Act-of-Faith slot order survives link sharing! */
const CODEC_VERSION = 1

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
 * Encodes a `BuildState` into a compact URL-safe `#build=<base64url>` hash string
 * preserving exact Act-of-Faith (`F`/`G`) selection order. Returns `""` for an empty build.
 */
export function encodeBuildToHash(state: BuildState): string {
  if (state.pickedIds.length === 0) return ''
  const cleanIds = state.pickedIds.filter(
    (id) => id > ROOT_NODE_ID && id < VAULT.meta.nodeCount && Boolean(NODE_BY_ID[id]),
  )
  if (cleanIds.length === 0) return ''

  const bytes = new Uint8Array(1 + cleanIds.length)
  bytes[0] = CODEC_VERSION
  for (let i = 0; i < cleanIds.length; i++) {
    bytes[1 + i] = cleanIds[i]
  }

  return `${HASH_PREFIX}${bytesToBase64Url(bytes)}`
}

/**
 * Safely decodes and validates a `#build=<base64url>` hash against Darktide tree rules:
 *   - Valid node IDs (`1..101`), deduplicated while preserving `F`/`G` selection order
 *   - Total cost `<= 30` points
 *   - No `exclusiveGroup` violations (max 2 Acts, max 1 Keystone, 4 modifier lock pairs)
 *   - Valid directed reachability from Root (`0`)
 */
export function decodeBuildFromHash(hash: string): BuildState | null {
  if (!hash || !hash.startsWith(HASH_PREFIX)) return null
  const token = hash.slice(HASH_PREFIX.length).trim()
  if (!token) return EMPTY_BUILD

  const bytes = base64UrlToBytes(token)
  if (!bytes || bytes.length < 1 || bytes[0] !== CODEC_VERSION) return null

  const pickedIds: number[] = []
  const pickedSet = new Set<number>()
  let points = 0

  for (let i = 1; i < bytes.length; i++) {
    const id = bytes[i]
    const node = NODE_BY_ID[id]
    if (!node || id === ROOT_NODE_ID || pickedSet.has(id)) continue

    if (points + node.cost > VAULT.meta.pointBudget) return null
    const { locked } = isLockedByExclusiveGroup(node, pickedSet)
    if (locked) return null

    pickedIds.push(id)
    pickedSet.add(id)
    points += node.cost
  }

  if (!isAllocatedGraphValid(pickedIds)) {
    return null
  }

  return { pickedIds }
}
