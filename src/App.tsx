import { useCallback, useEffect, useMemo, useRef, useState } from 'react'
import { BuildSummaryPanel } from './components/BuildSummaryPanel'
import { DockedNodeTooltip } from './components/DockedNodeTooltip'
import { KeywordDirectory } from './components/KeywordDirectory'
import { SearchFilterBar } from './components/SearchFilterBar'
import { SkillTreeSvg } from './components/SkillTreeSvg'
import {
  CLASS_BY_ID,
  DEFAULT_CLASS_ID,
  ENABLED_CLASSES,
  getCachedClassVault,
  loadClassVault,
} from './data/classRegistry'
import { PRESETS_BY_CLASS } from './data/presets'
import { buildVaultTaxonomy } from './design/taxonomy'
import {
  EMPTY_BUILD,
  evaluateTree,
  getPointsSpent,
  toggleNodeInBuild,
  type BuildState,
} from './engine/treeRules'
import {
  decodeHashPayload,
  encodeBuildToHash,
  validateDecodedBuild,
  type DecodedHashPayload,
} from './engine/urlCodec'
import { DAUNTLESS_VAULT, type ClassId, type VaultData } from './types/vault'

type LeftViewTab = 'all' | 'build' | 'keywords'

interface InitialSessionState {
  classId: ClassId
  vault: VaultData
  build: BuildState
  pendingPayload: DecodedHashPayload | null
}

function getInitialSessionFromUrl(): InitialSessionState {
  if (typeof window === 'undefined') {
    return {
      classId: DEFAULT_CLASS_ID,
      vault: DAUNTLESS_VAULT,
      build: EMPTY_BUILD,
      pendingPayload: null,
    }
  }

  const payload = decodeHashPayload(window.location.hash)
  if (!payload) {
    return {
      classId: DEFAULT_CLASS_ID,
      vault: DAUNTLESS_VAULT,
      build: EMPTY_BUILD,
      pendingPayload: null,
    }
  }

  const entry = CLASS_BY_ID[payload.classId]
  if (!entry || !entry.enabled) {
    return {
      classId: DEFAULT_CLASS_ID,
      vault: DAUNTLESS_VAULT,
      build: EMPTY_BUILD,
      pendingPayload: null,
    }
  }

  const cached = getCachedClassVault(payload.classId)
  if (cached) {
    const validated = validateDecodedBuild(payload.rawPickedIds, cached) ?? EMPTY_BUILD
    return {
      classId: payload.classId,
      vault: cached,
      build: validated,
      pendingPayload: null,
    }
  }

  return {
    classId: DEFAULT_CLASS_ID,
    vault: DAUNTLESS_VAULT,
    build: EMPTY_BUILD,
    pendingPayload: payload,
  }
}

export function App() {
  const initialSession = useMemo(() => getInitialSessionFromUrl(), [])

  const [activeClassId, setActiveClassId] = useState<ClassId>(initialSession.classId)
  const [vault, setVault] = useState<VaultData>(initialSession.vault)
  const [build, setBuild] = useState<BuildState>(initialSession.build)
  const [isLoadingClass, setIsLoadingClass] = useState<boolean>(
    initialSession.pendingPayload !== null,
  )
  const [activeFilters, setActiveFilters] = useState<string[]>([])
  const [hoveredKeywordId, setHoveredKeywordId] = useState<string | null>(null)
  const [hoveredNodeId, setHoveredNodeId] = useState<number | null>(null)
  const [selectedNodeId, setSelectedNodeId] = useState<number | null>(null)
  const [searchQuery, setSearchQuery] = useState('')
  const [statusMessage, setStatusMessage] = useState<string | null>(null)
  const [activeTab, setActiveTab] = useState<LeftViewTab>('all')
  const [mobilePane, setMobilePane] = useState<'tree' | 'vault'>('tree')
  const [copiedLink, setCopiedLink] = useState(false)
  const [presetsOpen, setPresetsOpen] = useState(false)
  const [classMenuOpen, setClassMenuOpen] = useState(false)
  const presetsRef = useRef<HTMLDivElement>(null)
  const classMenuRef = useRef<HTMLDivElement>(null)
  const classLoadSeqRef = useRef(0)

  const taxonomy = useMemo(() => buildVaultTaxonomy(vault), [vault])
  const activeClassEntry = CLASS_BY_ID[activeClassId]
  const activeClassName = vault.meta.displayName ?? activeClassEntry.name
  const classPresets = PRESETS_BY_CLASS[activeClassId]
  const canSwitchClasses = ENABLED_CLASSES.length > 1

  const pickedSet = useMemo(() => new Set<number>(build.pickedIds), [build.pickedIds])
  const pointsSpent = useMemo(
    () => getPointsSpent(build, vault, taxonomy),
    [build, vault, taxonomy],
  )
  const evaluations = useMemo(
    () => evaluateTree(build, vault, taxonomy),
    [build, vault, taxonomy],
  )

  const applyHashString = useCallback(async (hash: string) => {
    const payload = decodeHashPayload(hash)
    if (!payload) return
    const entry = CLASS_BY_ID[payload.classId]
    if (!entry || !entry.enabled) return

    const seq = ++classLoadSeqRef.current
    setIsLoadingClass(true)
    try {
      const targetVault = await loadClassVault(payload.classId)
      if (seq !== classLoadSeqRef.current) return
      const targetTaxonomy = buildVaultTaxonomy(targetVault)
      const validated = validateDecodedBuild(
        payload.rawPickedIds,
        targetVault,
        targetTaxonomy,
      )
      setActiveClassId(payload.classId)
      setVault(targetVault)
      setBuild(validated ?? EMPTY_BUILD)
      setActiveFilters([])
      setSelectedNodeId(null)
      setHoveredNodeId(null)
      setHoveredKeywordId(null)
      setStatusMessage(
        validated ? null : `Invalid build link for ${entry.name} — loaded empty tree.`,
      )
    } catch {
      if (seq === classLoadSeqRef.current) {
        setStatusMessage(`Could not load build for ${entry.name}.`)
      }
    } finally {
      if (seq === classLoadSeqRef.current) {
        setIsLoadingClass(false)
      }
    }
  }, [])

  // Complete initial async class load if URL hash targeted a non-default enabled class
  useEffect(() => {
    const payload = initialSession.pendingPayload
    if (!payload) return
    const entry = CLASS_BY_ID[payload.classId]

    let cancelled = false
    const seq = ++classLoadSeqRef.current
    void loadClassVault(payload.classId)
      .then((targetVault) => {
        if (cancelled || seq !== classLoadSeqRef.current) return
        const targetTaxonomy = buildVaultTaxonomy(targetVault)
        const validated = validateDecodedBuild(
          payload.rawPickedIds,
          targetVault,
          targetTaxonomy,
        )
        setActiveClassId(payload.classId)
        setVault(targetVault)
        setBuild(validated ?? EMPTY_BUILD)
        setActiveFilters([])
        setSelectedNodeId(null)
        setHoveredNodeId(null)
        setHoveredKeywordId(null)
        setStatusMessage(
          validated ? null : `Invalid build link for ${entry.name} — loaded empty tree.`,
        )
      })
      .catch(() => {
        if (!cancelled && seq === classLoadSeqRef.current) {
          setStatusMessage(`Could not load build for ${entry.name}.`)
        }
      })
      .finally(() => {
        if (!cancelled && seq === classLoadSeqRef.current) {
          setIsLoadingClass(false)
        }
      })

    return () => {
      cancelled = true
    }
  }, [initialSession.pendingPayload])

  // Keep URL `#build=<base64url>` hash continuously synced with current class & allocated nodes
  useEffect(() => {
    if (isLoadingClass) return
    const nextHash = encodeBuildToHash(build, vault, taxonomy)
    if (nextHash) {
      if (window.location.hash !== nextHash) {
        window.history.replaceState(null, '', nextHash)
      }
    } else if (window.location.hash.startsWith('#build=')) {
      window.history.replaceState(
        null,
        '',
        window.location.pathname + window.location.search,
      )
    }
  }, [build, vault, taxonomy, isLoadingClass])

  // Support pasting/navigating to a different `#build=...` hash in the same tab
  useEffect(() => {
    const onHashChange = () => {
      void applyHashString(window.location.hash)
    }
    window.addEventListener('hashchange', onHashChange)
    return () => window.removeEventListener('hashchange', onHashChange)
  }, [applyHashString])

  const handleSelectClass = useCallback(
    async (nextClassId: ClassId) => {
      setClassMenuOpen(false)
      setPresetsOpen(false)
      if (nextClassId === activeClassId) return

      const entry = CLASS_BY_ID[nextClassId]
      if (!entry || !entry.enabled) return

      const seq = ++classLoadSeqRef.current
      const cached = getCachedClassVault(nextClassId)
      if (cached) {
        setActiveClassId(nextClassId)
        setVault(cached)
        setBuild(EMPTY_BUILD)
        setActiveFilters([])
        setSelectedNodeId(null)
        setHoveredNodeId(null)
        setHoveredKeywordId(null)
        setSearchQuery('')
        setStatusMessage(null)
        return
      }

      setIsLoadingClass(true)
      try {
        const loaded = await loadClassVault(nextClassId)
        if (seq !== classLoadSeqRef.current) return
        setActiveClassId(nextClassId)
        setVault(loaded)
        setBuild(EMPTY_BUILD)
        setActiveFilters([])
        setSelectedNodeId(null)
        setHoveredNodeId(null)
        setHoveredKeywordId(null)
        setSearchQuery('')
        setStatusMessage(null)
      } catch {
        if (seq === classLoadSeqRef.current) {
          setStatusMessage(`Failed to load ${entry.name} vault.`)
        }
      } finally {
        if (seq === classLoadSeqRef.current) {
          setIsLoadingClass(false)
        }
      }
    },
    [activeClassId],
  )

  const toggleFilter = useCallback((keywordId: string) => {
    setActiveFilters((prev) =>
      prev.includes(keywordId)
        ? prev.filter((id) => id !== keywordId)
        : [...prev, keywordId],
    )
  }, [])

  const clearAllFilters = useCallback(() => {
    setActiveFilters([])
  }, [])

  const handleToggleAllocateNode = useCallback(
    (nodeId: number) => {
      setBuild((prev) => {
        const res = toggleNodeInBuild(prev, nodeId, vault, taxonomy)
        setStatusMessage(res.message ?? null)
        return res.next
      })
    },
    [vault, taxonomy],
  )

  const handleSelectNode = useCallback((nodeId: number | null) => {
    setSelectedNodeId(nodeId)
  }, [])

  const handleLoadPreset = useCallback(
    (presetId: string) => {
      const preset = classPresets.find((p) => p.id === presetId)
      if (!preset) return
      setBuild({ pickedIds: [...preset.pickedIds] })
      setPresetsOpen(false)
      setStatusMessage(
        `Loaded preset: ${preset.name} (${vault.meta.pointBudget}/${vault.meta.pointBudget})`,
      )
    },
    [classPresets, vault.meta.pointBudget],
  )

  const handleCopyShareUrl = useCallback(async () => {
    const hash = encodeBuildToHash(build, vault, taxonomy)
    const url =
      window.location.origin +
      window.location.pathname +
      window.location.search +
      hash
    try {
      await navigator.clipboard.writeText(url)
      setCopiedLink(true)
      setTimeout(() => setCopiedLink(false), 2000)
    } catch {
      setStatusMessage(`Share URL: ${url}`)
    }
  }, [build, vault, taxonomy])

  useEffect(() => {
    const onKeyDown = (e: KeyboardEvent) => {
      if (e.key === 'Escape') {
        setSelectedNodeId(null)
        setPresetsOpen(false)
        setClassMenuOpen(false)
      }
    }
    const onPointerDown = (e: PointerEvent) => {
      const target = e.target as Node
      if (
        presetsOpen &&
        presetsRef.current &&
        !presetsRef.current.contains(target)
      ) {
        setPresetsOpen(false)
      }
      if (
        classMenuOpen &&
        classMenuRef.current &&
        !classMenuRef.current.contains(target)
      ) {
        setClassMenuOpen(false)
      }
    }
    window.addEventListener('keydown', onKeyDown)
    window.addEventListener('pointerdown', onPointerDown)
    return () => {
      window.removeEventListener('keydown', onKeyDown)
      window.removeEventListener('pointerdown', onPointerDown)
    }
  }, [presetsOpen, classMenuOpen])

  const selectedNode =
    selectedNodeId !== null ? (taxonomy.nodeById[selectedNodeId] ?? null) : null
  const selectedEval =
    selectedNodeId !== null ? (evaluations[selectedNodeId] ?? null) : null
  const effectiveHoveredNodeId = hoveredNodeId ?? selectedNodeId

  return (
    <div className="flex h-dvh w-full flex-col overflow-hidden bg-[#080B10] text-slate-100 lg:flex-row">
      {/* Mobile Top Bar: Class Switcher + Pane Switcher (Hidden on Desktop) */}
      <div className="flex shrink-0 items-center justify-between gap-2 border-b border-slate-800 bg-[#0A0E15] px-3 py-2 lg:hidden">
        <div className="flex min-w-0 items-center gap-1.5">
          {canSwitchClasses ? (
            <select
              aria-label="Select Class"
              value={activeClassId}
              disabled={isLoadingClass}
              onChange={(e) => void handleSelectClass(e.target.value as ClassId)}
              className="max-w-[155px] truncate rounded-md border border-slate-700 bg-slate-900 px-2 py-1 text-xs font-bold text-amber-100 focus:border-amber-400/70 focus:outline-none"
            >
              {ENABLED_CLASSES.map((cls) => (
                <option key={cls.id} value={cls.id}>
                  {cls.name}
                </option>
              ))}
            </select>
          ) : (
            <span className="truncate text-xs font-bold tracking-wide text-amber-100">
              ✦ {activeClassEntry.shortName}
            </span>
          )}
          <span className="shrink-0 rounded-full border border-amber-400/40 bg-amber-500/15 px-1.5 py-0.5 text-[11px] font-bold text-amber-200 tabular-nums">
            {pointsSpent}/{vault.meta.pointBudget}
          </span>
        </div>
        <div className="flex shrink-0 items-center gap-1 rounded-lg border border-slate-800 bg-[#070A0F] p-0.5">
          <button
            type="button"
            onClick={() => setMobilePane('tree')}
            className={[
              'rounded-md px-2.5 py-1 text-xs font-semibold transition',
              mobilePane === 'tree'
                ? 'bg-amber-500/20 text-amber-200'
                : 'text-slate-400',
            ].join(' ')}
          >
            Skill Tree
          </button>
          <button
            type="button"
            onClick={() => setMobilePane('vault')}
            className={[
              'rounded-md px-2.5 py-1 text-xs font-semibold transition',
              mobilePane === 'vault'
                ? 'bg-amber-500/20 text-amber-200'
                : 'text-slate-400',
            ].join(' ')}
          >
            Build &amp; Vault
          </button>
        </div>
      </div>

      {/* LEFT PANEL (~44% on desktop, full screen on mobile when 'vault' is active) */}
      <aside
        className={[
          'min-h-0 w-full min-w-0 flex-col overflow-hidden border-slate-800/90 bg-[#0C1018] lg:flex lg:h-full lg:w-[44%] lg:min-w-[460px] lg:border-r',
          mobilePane === 'vault' ? 'flex flex-1' : 'hidden',
        ].join(' ')}
      >
        {/* Header Bar with Class Selector, Presets Loader, Share URL, Reset, & Point Counter */}
        <header className="relative z-30 flex shrink-0 flex-wrap items-center justify-between gap-2 border-b border-amber-500/20 bg-[#0A0E15] px-4 py-3">
          <div className="flex items-center gap-2.5">
            <span className="inline-flex h-7 w-7 items-center justify-center rounded-full border border-amber-400/50 bg-amber-500/15 text-xs text-amber-300">
              ✦
            </span>
            <div>
              <h1 className="text-sm font-bold tracking-wide text-amber-100">
                Sanctuary Vault
              </h1>
              <div ref={classMenuRef} className="relative mt-0.5 flex items-center gap-1.5">
                {canSwitchClasses ? (
                  <>
                    <button
                      type="button"
                      disabled={isLoadingClass}
                      onClick={() => setClassMenuOpen((v) => !v)}
                      className="inline-flex items-center gap-1.5 rounded border border-slate-700/80 bg-slate-800/70 px-1.5 py-0.5 text-[11px] font-semibold text-slate-200 transition hover:border-amber-400/60 hover:text-white disabled:opacity-50"
                    >
                      <span
                        className="inline-block h-2 w-2 rounded-full"
                        style={{ backgroundColor: activeClassEntry.accentHex }}
                      />
                      <span>{activeClassName}</span>
                      <span className="text-[10px] text-slate-400">▾</span>
                    </button>
                    <span className="text-[11px] text-slate-500">
                      · Patch {vault.meta.patch}
                    </span>

                    {classMenuOpen && (
                      <div className="absolute top-full left-0 z-50 mt-1.5 w-64 rounded-xl border border-slate-700/95 bg-[#0B1019] p-1.5 shadow-2xl">
                        <div className="mb-1 px-2 py-1 text-[10px] font-bold tracking-wider text-amber-300/90 uppercase">
                          Select Operative Class
                        </div>
                        <div className="space-y-1">
                          {ENABLED_CLASSES.map((cls) => {
                            const isCurrent = cls.id === activeClassId
                            return (
                              <button
                                key={cls.id}
                                type="button"
                                onClick={() => void handleSelectClass(cls.id)}
                                className={[
                                  'flex w-full items-start gap-2 rounded-lg border px-2.5 py-1.5 text-left transition',
                                  isCurrent
                                    ? 'border-amber-400/60 bg-amber-500/15'
                                    : 'border-transparent bg-transparent hover:border-slate-700 hover:bg-slate-800/70',
                                ].join(' ')}
                              >
                                <span
                                  className="mt-1 inline-block h-2.5 w-2.5 shrink-0 rounded-full"
                                  style={{ backgroundColor: cls.accentHex }}
                                />
                                <div className="min-w-0">
                                  <div className="text-xs font-bold text-slate-100">
                                    {cls.name}
                                  </div>
                                  <div className="truncate text-[10px] text-slate-400">
                                    {cls.subtitle}
                                  </div>
                                </div>
                              </button>
                            )
                          })}
                        </div>
                      </div>
                    )}
                  </>
                ) : (
                  <p className="flex items-center gap-1.5 text-xs text-slate-400">
                    <span
                      className="inline-block h-1.5 w-1.5 rounded-full"
                      style={{ backgroundColor: activeClassEntry.accentHex }}
                    />
                    <span>
                      {activeClassName} · Patch {vault.meta.patch}
                    </span>
                  </p>
                )}
              </div>
            </div>
          </div>

          <div className="flex items-center gap-1.5">
            {/* Presets Popover Menu */}
            {classPresets.length > 0 && (
              <div ref={presetsRef} className="relative">
                <button
                  type="button"
                  onClick={() => setPresetsOpen((v) => !v)}
                  className="rounded-md border border-slate-700 bg-slate-800/80 px-2.5 py-1.5 text-xs font-semibold text-slate-200 transition hover:border-amber-400/60 hover:text-white"
                >
                  Presets ▾
                </button>

                {presetsOpen && (
                  <div className="fixed inset-x-3 top-24 z-50 max-h-[70vh] overflow-y-auto rounded-xl border border-slate-700/95 bg-[#0B1019] p-2.5 shadow-2xl sm:absolute sm:inset-x-auto sm:top-auto sm:right-0 sm:mt-1.5 sm:w-80">
                    <div className="mb-2 px-1 text-[11px] font-bold tracking-wider text-amber-300/90 uppercase">
                      Verified Patch {vault.meta.patch} Builds ({vault.meta.pointBudget}/
                      {vault.meta.pointBudget})
                    </div>
                    <div className="space-y-1.5">
                      {classPresets.map((preset) => (
                        <button
                          key={preset.id}
                          type="button"
                          onClick={() => handleLoadPreset(preset.id)}
                          className="w-full rounded-lg border border-slate-800 bg-[#101623] p-2.5 text-left transition hover:border-amber-400/60 hover:bg-[#151D2E]"
                        >
                          <div className="flex items-center justify-between gap-2">
                            <span className="text-xs font-bold text-amber-100">
                              {preset.name}
                            </span>
                            <span className="shrink-0 rounded bg-purple-500/20 px-1.5 py-0.5 text-[11px] font-semibold text-purple-200">
                              {preset.keystone}
                            </span>
                          </div>
                          <p className="mt-1 text-xs leading-snug text-slate-300">
                            {preset.tagline}
                          </p>
                        </button>
                      ))}
                    </div>
                  </div>
                )}
              </div>
            )}

            {/* Share #build=... URL Button */}
            <button
              type="button"
              onClick={handleCopyShareUrl}
              title="Copy shareable #build= URL to clipboard"
              className={[
                'rounded-md border px-2.5 py-1.5 text-xs font-semibold transition',
                copiedLink
                  ? 'border-emerald-400/60 bg-emerald-500/20 text-emerald-200'
                  : 'border-slate-700 bg-slate-800/80 text-slate-200 hover:border-amber-400/60 hover:text-white',
              ].join(' ')}
            >
              {copiedLink ? '✓ Copied' : 'Share'}
            </button>

            {build.pickedIds.length > 0 && (
              <button
                type="button"
                onClick={() => {
                  setBuild(EMPTY_BUILD)
                  setStatusMessage(null)
                }}
                className="rounded-md border border-slate-700 bg-slate-800/80 px-2.5 py-1.5 text-xs font-medium text-slate-300 transition hover:border-rose-400/50 hover:text-rose-200"
              >
                Reset
              </button>
            )}

            <div className="ml-0.5 rounded-full border border-amber-400/50 bg-amber-500/15 px-3 py-1 text-xs font-bold text-amber-200 tabular-nums">
              {pointsSpent} / {vault.meta.pointBudget}
            </div>
          </div>
        </header>

        {/* Rule / Preset Feedback Toast */}
        {statusMessage && (
          <div className="flex shrink-0 items-center justify-between border-b border-amber-500/30 bg-amber-950/40 px-4 py-1.5 text-xs text-amber-200">
            <span className="truncate">{statusMessage}</span>
            <button
              type="button"
              onClick={() => setStatusMessage(null)}
              className="ml-2 text-amber-300/80 hover:text-white"
            >
              ×
            </button>
          </div>
        )}

        {/* Sticky Search & Unified Active Filter Pill Bar */}
        <SearchFilterBar
          vault={vault}
          taxonomy={taxonomy}
          searchQuery={searchQuery}
          onSearchQueryChange={setSearchQuery}
          activeFilters={activeFilters}
          onToggleFilter={toggleFilter}
          onClearAllFilters={clearAllFilters}
          onHoverKeyword={setHoveredKeywordId}
          onHoverNode={setHoveredNodeId}
          onSelectNode={handleSelectNode}
          pickedSet={pickedSet}
        />

        {/* Split Top Slot Tooltip (Click-Only, max-h-[40vh] internal scroll, collapses to 0px when closed) */}
        <DockedNodeTooltip
          key={`${vault.meta.archetype}-${selectedNode?.id ?? 'closed'}`}
          vault={vault}
          taxonomy={taxonomy}
          node={selectedNode}
          evaluation={selectedEval}
          activeFilters={activeFilters}
          pickedSet={pickedSet}
          onToggleFilter={toggleFilter}
          onHoverKeyword={setHoveredKeywordId}
          onHoverNode={setHoveredNodeId}
          onSelectNode={handleSelectNode}
          onToggleAllocateNode={handleToggleAllocateNode}
          onClose={() => setSelectedNodeId(null)}
        />

        {/* Quick View Tabs */}
        <div className="flex shrink-0 items-center gap-1 border-b border-slate-800/90 bg-[#0B0F17] px-4 py-1.5">
          {(
            [
              { id: 'all', label: 'All' },
              {
                id: 'build',
                label: `Build (${pointsSpent}/${vault.meta.pointBudget})`,
              },
              { id: 'keywords', label: `Keywords (${vault.keywords.length})` },
            ] as const
          ).map((tab) => (
            <button
              key={tab.id}
              type="button"
              onClick={() => setActiveTab(tab.id)}
              className={[
                'rounded-md px-3 py-1 text-xs font-semibold transition',
                activeTab === tab.id
                  ? 'border border-amber-400/50 bg-amber-500/15 text-amber-200'
                  : 'text-slate-400 hover:bg-slate-800/70 hover:text-slate-200',
              ].join(' ')}
            >
              {tab.label}
            </button>
          ))}
        </div>

        {/* Scrollable Lower Vault Slot: Selected Build Summary & 4-Quadrant Keyword Directory */}
        <div className="min-w-0 flex-1 space-y-3 overflow-x-hidden overflow-y-auto p-3 sm:p-3.5">
          {(activeTab === 'all' || activeTab === 'build') && (
            <BuildSummaryPanel
              key={`summary-${vault.meta.archetype}`}
              vault={vault}
              taxonomy={taxonomy}
              pickedIds={build.pickedIds}
              selectedNodeId={selectedNodeId}
              activeFilters={activeFilters}
              onHoverKeyword={setHoveredKeywordId}
              onHoverNode={setHoveredNodeId}
              onSelectNode={handleSelectNode}
            />
          )}

          {(activeTab === 'all' || activeTab === 'keywords') && (
            <KeywordDirectory
              key={`kwdir-${vault.meta.archetype}`}
              vault={vault}
              taxonomy={taxonomy}
              searchQuery={searchQuery}
              pickedSet={pickedSet}
              activeFilters={activeFilters}
              selectedNodeId={selectedNodeId}
              onToggleFilter={toggleFilter}
              onHoverKeyword={setHoveredKeywordId}
              onHoverNode={setHoveredNodeId}
              onSelectNode={handleSelectNode}
            />
          )}
        </div>
      </aside>

      {/* RIGHT PANEL (~56% on desktop, full screen on mobile when 'tree' is active) */}
      <main
        className={[
          'relative h-full flex-1 items-center justify-center overflow-hidden bg-[#070A0F] p-2 lg:flex',
          mobilePane === 'tree' ? 'flex min-h-0' : 'hidden',
        ].join(' ')}
      >
        <SkillTreeSvg
          key={vault.meta.archetype}
          vault={vault}
          taxonomy={taxonomy}
          pickedSet={pickedSet}
          evaluations={evaluations}
          selectedNodeId={selectedNodeId}
          hoveredNodeId={
            hoveredKeywordId !== null ? hoveredNodeId : effectiveHoveredNodeId
          }
          hoveredKeywordId={hoveredKeywordId}
          activeFilters={activeFilters}
          onHoverNode={setHoveredNodeId}
          onSelectNode={handleSelectNode}
          onToggleAllocateNode={handleToggleAllocateNode}
        />
      </main>
    </div>
  )
}

export default App
