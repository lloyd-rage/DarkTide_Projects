import { useCallback, useEffect, useMemo, useRef, useState } from 'react'
import { BuildSummaryPanel } from './components/BuildSummaryPanel'
import { DockedNodeTooltip } from './components/DockedNodeTooltip'
import { KeywordDirectory } from './components/KeywordDirectory'
import { SearchFilterBar } from './components/SearchFilterBar'
import { SkillTreeSvg } from './components/SkillTreeSvg'
import { BUILD_PRESETS } from './data/presets'
import { NODE_BY_ID } from './design/taxonomy'
import {
  EMPTY_BUILD,
  evaluateTree,
  getPointsSpent,
  toggleNodeInBuild,
  type BuildState,
} from './engine/treeRules'
import { decodeBuildFromHash, encodeBuildToHash } from './engine/urlCodec'
import { VAULT } from './types/vault'

type LeftViewTab = 'all' | 'build' | 'keywords'

function getInitialBuildFromUrl(): BuildState {
  if (typeof window === 'undefined') return EMPTY_BUILD
  return decodeBuildFromHash(window.location.hash) ?? EMPTY_BUILD
}

export function App() {
  const [build, setBuild] = useState<BuildState>(getInitialBuildFromUrl)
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
  const presetsRef = useRef<HTMLDivElement>(null)

  const pickedSet = useMemo(() => new Set<number>(build.pickedIds), [build.pickedIds])
  const pointsSpent = useMemo(() => getPointsSpent(build), [build])
  const evaluations = useMemo(() => evaluateTree(build), [build])

  // Keep URL `#build=<base64url>` hash continuously synced with current allocated nodes
  useEffect(() => {
    const nextHash = encodeBuildToHash(build)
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
  }, [build])

  // Support pasting/navigating to a different `#build=...` hash in the same tab
  useEffect(() => {
    const onHashChange = () => {
      const decoded = decodeBuildFromHash(window.location.hash)
      if (decoded) {
        setBuild(decoded)
        setStatusMessage(null)
      }
    }
    window.addEventListener('hashchange', onHashChange)
    return () => window.removeEventListener('hashchange', onHashChange)
  }, [])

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

  const handleToggleAllocateNode = useCallback((nodeId: number) => {
    setBuild((prev) => {
      const res = toggleNodeInBuild(prev, nodeId)
      setStatusMessage(res.message ?? null)
      return res.next
    })
  }, [])

  const handleSelectNode = useCallback((nodeId: number | null) => {
    setSelectedNodeId(nodeId)
  }, [])

  const handleLoadPreset = useCallback((presetId: string) => {
    const preset = BUILD_PRESETS.find((p) => p.id === presetId)
    if (!preset) return
    setBuild({ pickedIds: [...preset.pickedIds] })
    setPresetsOpen(false)
    setStatusMessage(`Loaded preset: ${preset.name} (30/30)`)
  }, [])

  const handleCopyShareUrl = useCallback(async () => {
    const hash = encodeBuildToHash(build)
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
  }, [build])

  useEffect(() => {
    const onKeyDown = (e: KeyboardEvent) => {
      if (e.key === 'Escape') {
        setSelectedNodeId(null)
        setPresetsOpen(false)
      }
    }
    const onPointerDown = (e: PointerEvent) => {
      if (
        presetsOpen &&
        presetsRef.current &&
        !presetsRef.current.contains(e.target as Node)
      ) {
        setPresetsOpen(false)
      }
    }
    window.addEventListener('keydown', onKeyDown)
    window.addEventListener('pointerdown', onPointerDown)
    return () => {
      window.removeEventListener('keydown', onKeyDown)
      window.removeEventListener('pointerdown', onPointerDown)
    }
  }, [presetsOpen])

  const selectedNode = selectedNodeId !== null ? NODE_BY_ID[selectedNodeId] : null
  const selectedEval = selectedNodeId !== null ? evaluations[selectedNodeId] : null
  const effectiveHoveredNodeId = hoveredNodeId ?? selectedNodeId

  return (
    <div className="flex h-dvh w-full flex-col overflow-hidden bg-[#080B10] text-slate-100 lg:flex-row">
      {/* Mobile Pane Switcher (Hidden on Desktop) */}
      <div className="flex shrink-0 items-center justify-between gap-2 border-b border-slate-800 bg-[#0A0E15] px-3 py-2 lg:hidden">
        <span className="truncate text-xs font-bold tracking-wide text-amber-100">
          ✦ Sanctuary Vault ({pointsSpent}/{VAULT.meta.pointBudget})
        </span>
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
        {/* Header Bar with Presets Loader, Share URL, Reset, & 0–30 Point Counter */}
        <header className="relative z-30 flex shrink-0 flex-wrap items-center justify-between gap-2 border-b border-amber-500/20 bg-[#0A0E15] px-4 py-3">
          <div className="flex items-center gap-2.5">
            <span className="inline-flex h-7 w-7 items-center justify-center rounded-full border border-amber-400/50 bg-amber-500/15 text-xs text-amber-300">
              ✦
            </span>
            <div>
              <h1 className="text-sm font-bold tracking-wide text-amber-100">
                Sanctuary Vault
              </h1>
              <p className="text-xs text-slate-400">
                Sisters Novitiate · Patch {VAULT.meta.patch}
              </p>
            </div>
          </div>

          <div className="flex items-center gap-1.5">
            {/* Presets Popover Menu */}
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
                    Verified Patch {VAULT.meta.patch} Builds (30/30)
                  </div>
                  <div className="space-y-1.5">
                    {BUILD_PRESETS.map((preset) => (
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
              {pointsSpent} / {VAULT.meta.pointBudget}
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
          key={selectedNode?.id ?? 'closed'}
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
                label: `Build (${pointsSpent}/${VAULT.meta.pointBudget})`,
              },
              { id: 'keywords', label: `Keywords (${VAULT.keywords.length})` },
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
