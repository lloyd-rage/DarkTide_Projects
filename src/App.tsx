import { useCallback, useEffect, useMemo, useState } from 'react'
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
  const [copiedLink, setCopiedLink] = useState(false)
  const [presetsOpen, setPresetsOpen] = useState(false)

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
    window.addEventListener('keydown', onKeyDown)
    return () => window.removeEventListener('keydown', onKeyDown)
  }, [])

  const selectedNode = selectedNodeId !== null ? NODE_BY_ID[selectedNodeId] : null
  const selectedEval = selectedNodeId !== null ? evaluations[selectedNodeId] : null
  const effectiveHoveredNodeId = hoveredNodeId ?? selectedNodeId

  return (
    <div className="flex h-screen w-screen overflow-hidden bg-[#080B10] text-slate-100">
      {/* LEFT PANEL (~45%): Sticky Header -> Search & Filter Bar -> Docked Split Top Slot Tooltip -> Scrollable Vault */}
      <aside className="flex h-full w-[45%] min-w-[475px] flex-col border-r border-slate-800/90 bg-[#0C1018]">
        {/* Header Bar with Presets Loader, Share URL, Reset, & 0–30 Point Counter */}
        <header className="relative z-30 flex shrink-0 flex-wrap items-center justify-between gap-2 border-b border-amber-500/20 bg-[#0A0E15] px-4 py-2.5">
          <div className="flex items-center gap-2.5">
            <span className="inline-flex h-6 w-6 items-center justify-center rounded-full border border-amber-400/60 bg-amber-500/15 text-xs text-amber-300">
              ✦
            </span>
            <div>
              <h1 className="text-sm font-bold tracking-wider text-amber-100 uppercase">
                Sanctuary Vault · Sisters Novitiate
              </h1>
              <p className="text-[11px] text-slate-400">
                Patch {VAULT.meta.patch} · Click to inspect · Double-click to allocate
              </p>
            </div>
          </div>

          <div className="flex items-center gap-1.5">
            {/* Presets Popover Menu */}
            <div className="relative">
              <button
                type="button"
                onClick={() => setPresetsOpen((v) => !v)}
                className="rounded-md border border-slate-700 bg-slate-800/80 px-2.5 py-1 text-[11px] font-semibold text-slate-200 transition hover:border-amber-400/60 hover:text-white"
              >
                Presets ▾
              </button>

              {presetsOpen && (
                <div className="absolute left-0 z-50 mt-1.5 max-h-[75vh] w-80 max-w-[calc(100vw-2rem)] overflow-y-auto rounded-xl border border-slate-700/95 bg-[#0B1019] p-2 shadow-2xl">
                  <div className="mb-1.5 px-1 text-[10px] font-bold tracking-wider text-amber-300/90 uppercase">
                    Verified Patch {VAULT.meta.patch} 30/30 Builds
                  </div>
                  <div className="space-y-1.5">
                    {BUILD_PRESETS.map((preset) => (
                      <button
                        key={preset.id}
                        type="button"
                        onClick={() => handleLoadPreset(preset.id)}
                        className="w-full rounded-lg border border-slate-800 bg-[#101623] p-2 text-left transition hover:border-amber-400/60 hover:bg-[#151D2E]"
                      >
                        <div className="flex items-center justify-between">
                          <span className="text-xs font-bold text-amber-100">
                            {preset.name}
                          </span>
                          <span className="rounded bg-purple-500/20 px-1.5 py-0.5 text-[10px] font-semibold text-purple-200">
                            {preset.keystone}
                          </span>
                        </div>
                        <p className="mt-1 text-[11px] leading-snug text-slate-400">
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
                'rounded-md border px-2.5 py-1 text-[11px] font-semibold transition',
                copiedLink
                  ? 'border-emerald-400/60 bg-emerald-500/20 text-emerald-200'
                  : 'border-slate-700 bg-slate-800/80 text-slate-200 hover:border-amber-400/60 hover:text-white',
              ].join(' ')}
            >
              {copiedLink ? '✓ Link Copied' : 'Share URL'}
            </button>

            {build.pickedIds.length > 0 && (
              <button
                type="button"
                onClick={() => {
                  setBuild(EMPTY_BUILD)
                  setStatusMessage(null)
                }}
                className="rounded-md border border-slate-700 bg-slate-800/80 px-2 py-1 text-[11px] font-medium text-slate-300 transition hover:border-rose-400/50 hover:text-rose-200"
              >
                Reset
              </button>
            )}

            <div className="rounded-full border border-amber-400/50 bg-amber-500/15 px-2.5 py-1 text-xs font-bold text-amber-200">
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
              { id: 'all', label: 'Unified View (Build + Keywords)' },
              {
                id: 'build',
                label: `Build at a Glance (${pointsSpent}/${VAULT.meta.pointBudget})`,
              },
              { id: 'keywords', label: `Keywords (${VAULT.keywords.length})` },
            ] as const
          ).map((tab) => (
            <button
              key={tab.id}
              type="button"
              onClick={() => setActiveTab(tab.id)}
              className={[
                'rounded-md px-2.5 py-1 text-[11px] font-semibold transition',
                activeTab === tab.id
                  ? 'border border-amber-400/50 bg-amber-500/15 text-amber-200'
                  : 'text-slate-400 hover:bg-slate-800/70 hover:text-slate-200',
              ].join(' ')}
            >
              {tab.label}
            </button>
          ))}
        </div>

        {/* Scrollable Lower Vault Slot: Selected Build Summary, Build List & 4-Quadrant Keyword Directory */}
        <div className="flex-1 space-y-4 overflow-y-auto p-4">
          {(activeTab === 'all' || activeTab === 'build') && (
            <BuildSummaryPanel
              pickedIds={build.pickedIds}
              selectedNodeId={selectedNodeId}
              activeFilters={activeFilters}
              onToggleFilter={toggleFilter}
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

      {/* RIGHT PANEL (~55%): Fixed, Non-Adjustable 102-Node Full-Tree Overview */}
      <main
        className="relative flex h-full flex-1 items-center justify-center overflow-hidden bg-[#070A0F] p-2"
        onClick={() => setPresetsOpen(false)}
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
