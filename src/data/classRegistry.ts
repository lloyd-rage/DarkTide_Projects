import { DAUNTLESS_VAULT, type ClassId, type VaultData } from '../types/vault'

export interface ClassRegistryEntry {
  id: ClassId
  /** Stable numeric index used in `v2` URL build hashes (`0..7`) — DO NOT reorder */
  codecIndex: number
  name: string
  shortName: string
  subtitle: string
  enabled: boolean
  accentHex: string
}

export const CLASS_REGISTRY: readonly ClassRegistryEntry[] = [
  {
    id: 'dauntless',
    codecIndex: 0,
    name: 'Sisters Novitiate',
    shortName: 'Novitiate',
    subtitle: 'Adepta Sororitas · Acts of Faith',
    enabled: true,
    accentHex: '#e5c16c',
  },
  {
    id: 'veteran',
    codecIndex: 1,
    name: 'Veteran',
    shortName: 'Veteran',
    subtitle: 'Astra Militarum · Marksman & Squad Leader',
    enabled: true,
    accentHex: '#60a5fa',
  },
  {
    id: 'zealot',
    codecIndex: 2,
    name: 'Zealot',
    shortName: 'Zealot',
    subtitle: 'Adeptus Ministorum · Fanatic & Martyr',
    enabled: true,
    accentHex: '#f87171',
  },
  {
    id: 'psyker',
    codecIndex: 3,
    name: 'Psyker',
    shortName: 'Psyker',
    subtitle: 'Scholastica Psykana · Warp & Peril',
    enabled: true,
    accentHex: '#a78bfa',
  },
  {
    id: 'ogryn',
    codecIndex: 4,
    name: 'Ogryn',
    shortName: 'Ogryn',
    subtitle: 'Abhuman Auxiliary · Bulwark & Heavy Gunner',
    enabled: true,
    accentHex: '#fb923c',
  },
  {
    id: 'adamant',
    codecIndex: 5,
    name: 'Arbites',
    shortName: 'Arbites',
    subtitle: 'Adeptus Arbites · Cyber-Mastiff & Enforcer',
    enabled: true,
    accentHex: '#38bdf8',
  },
  {
    id: 'broker',
    codecIndex: 6,
    name: 'Hive Scum',
    shortName: 'Hive Scum',
    subtitle: 'Underhive Outlaw · Chem & Toxin',
    enabled: true,
    accentHex: '#4ade80',
  },
  {
    id: 'cryptic',
    codecIndex: 7,
    name: 'Skitarii',
    shortName: 'Skitarii',
    subtitle: 'Adeptus Mechanicus · Radial Cog-Wheel',
    enabled: true,
    accentHex: '#f43f5e',
  },
] as const

export const CLASS_BY_ID: Record<ClassId, ClassRegistryEntry> = Object.fromEntries(
  CLASS_REGISTRY.map((entry) => [entry.id, entry]),
) as Record<ClassId, ClassRegistryEntry>

export const CLASS_ID_BY_CODEC_INDEX: Readonly<Record<number, ClassId>> = Object.fromEntries(
  CLASS_REGISTRY.map((entry) => [entry.codecIndex, entry.id]),
)

export const ENABLED_CLASSES: readonly ClassRegistryEntry[] = CLASS_REGISTRY.filter(
  (entry) => entry.enabled,
)

export const DEFAULT_CLASS_ID: ClassId = 'dauntless'

const vaultCache = new Map<ClassId, VaultData>([['dauntless', DAUNTLESS_VAULT]])

/**
 * Synchronously returns a class vault if it is already loaded in memory (`dauntless` is always eager).
 */
export function getCachedClassVault(classId: ClassId): VaultData | undefined {
  return vaultCache.get(classId)
}

/**
 * Lazily loads and caches a class's compiled `*_vault.json`.
 * `dauntless` is eagerly imported for zero-latency default startup; additional classes use dynamic `import()`
 * as their `src/data/<class>_vault.json` files are compiled in Phases 2A–8A.
 */
export async function loadClassVault(classId: ClassId): Promise<VaultData> {
  const cached = vaultCache.get(classId)
  if (cached) return cached

  let loaded: VaultData
  switch (classId) {
    case 'dauntless':
      loaded = DAUNTLESS_VAULT
      break
    case 'veteran': {
      const mod = await import('./veteran_vault.json')
      loaded = mod.default as unknown as VaultData
      break
    }
    case 'zealot': {
      const mod = await import('./zealot_vault.json')
      loaded = mod.default as unknown as VaultData
      break
    }
    case 'psyker': {
      const mod = await import('./psyker_vault.json')
      loaded = mod.default as unknown as VaultData
      break
    }
    case 'ogryn': {
      const mod = await import('./ogryn_vault.json')
      loaded = mod.default as unknown as VaultData
      break
    }
    case 'adamant': {
      const mod = await import('./adamant_vault.json')
      loaded = mod.default as unknown as VaultData
      break
    }
    case 'broker': {
      const mod = await import('./broker_vault.json')
      loaded = mod.default as unknown as VaultData
      break
    }
    case 'cryptic': {
      const mod = await import('./cryptic_vault.json')
      loaded = mod.default as unknown as VaultData
      break
    }
    default:
      throw new Error(`Class vault "${classId}" is not yet enabled or compiled.`)
  }

  vaultCache.set(classId, loaded)
  return loaded
}
