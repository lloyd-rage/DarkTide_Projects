import { useMemo, useRef, useState } from 'react'
import { getNodeAccentColor, type VaultTaxonomy } from '../design/taxonomy'
import type { VaultData } from '../types/vault'
import { KeywordPill } from './KeywordPill'

export interface SearchFilterBarProps {
  vault: VaultData
  taxonomy: VaultTaxonomy
  searchQuery: string
  onSearchQueryChange: (q: string) => void
  activeFilters: readonly string[]
  onToggleFilter: (keywordId: string) => void
  onClearAllFilters: () => void
  onHoverKeyword: (keywordId: string | null) => void
  onHoverNode: (nodeId: number | null) => void
  onSelectNode: (nodeId: number) => void
  pickedSet: ReadonlySet<number>
}

export function SearchFilterBar({
  vault,
  taxonomy,
  searchQuery,
  onSearchQueryChange,
  activeFilters,
  onToggleFilter,
  onClearAllFilters,
  onHoverKeyword,
  onHoverNode,
  onSelectNode,
  pickedSet,
}: SearchFilterBarProps) {
  const [isFocused, setIsFocused] = useState(false)
  const containerRef = useRef<HTMLDivElement>(null)

  const typeahead = useMemo(() => {
    const q = searchQuery.trim().toLowerCase()
    if (!q) return { keywords: [], nodes: [] }

    const keywords = vault.keywords
      .filter(
        (kw) =>
          kw.label.toLowerCase().includes(q) ||
          kw.material.toLowerCase().includes(q) ||
          kw.definition.toLowerCase().includes(q),
      )
      .slice(0, 8)

    const nodes = vault.nodes
      .filter(
        (n) =>
          n.id !== 0 &&
          (n.name.toLowerCase().includes(q) || n.desc.toLowerCase().includes(q)),
      )
      .slice(0, 6)

    return { keywords, nodes }
  }, [searchQuery, vault])

  const showDropdown =
    isFocused &&
    searchQuery.trim().length > 0 &&
    (typeahead.keywords.length > 0 || typeahead.nodes.length > 0)

  return (
    <div
      ref={containerRef}
      className="relative z-20 space-y-2 border-b border-slate-800/90 bg-[#0E131D] px-4 py-2.5"
    >
      {/* Typeahead Search Input */}
      <div className="relative">
        <span className="pointer-events-none absolute inset-y-0 left-3 flex items-center text-xs text-slate-500">
          ⌕
        </span>
        <input
          type="search"
          value={searchQuery}
          onFocus={() => setIsFocused(true)}
          onBlur={() => {
            // Delay slightly so clicks on dropdown pills/rows register cleanly
            setTimeout(() => setIsFocused(false), 150)
          }}
          onKeyDown={(e) => {
            if (e.key === 'Escape') {
              setIsFocused(false)
              ;(e.currentTarget as HTMLInputElement).blur()
            }
          }}
          onChange={(e) => onSearchQueryChange(e.target.value)}
          placeholder="Search keywords, triggers, effects, or talents..."
          className="w-full rounded-lg border border-slate-700/80 bg-[#080B11] py-2 pr-8 pl-8 text-[13px] text-slate-100 placeholder-slate-500 focus:border-amber-400/70 focus:outline-none"
        />
        {searchQuery && (
          <button
            type="button"
            onClick={() => onSearchQueryChange('')}
            className="absolute inset-y-0 right-2.5 flex items-center text-xs text-slate-400 hover:text-white"
            title="Clear search"
          >
            ×
          </button>
        )}

        {/* Typeahead Popover: Add Keyword Filter Pills OR Jump to Node Tooltip */}
        {showDropdown && (
          <div className="absolute top-full right-0 left-0 mt-1.5 max-h-72 overflow-y-auto rounded-xl border border-slate-700/90 bg-[#0B1019] p-2.5 shadow-2xl">
            {typeahead.keywords.length > 0 && (
              <div className="mb-2">
                <div className="mb-1.5 text-[10px] font-bold tracking-wider text-slate-400 uppercase">
                  Click Keyword to Toggle Filter Pill
                </div>
                <div className="flex flex-wrap gap-1.5">
                  {typeahead.keywords.map((kw) => {
                    const sel = kw.nodes.reduce(
                      (acc, nid) => acc + (pickedSet.has(nid) ? 1 : 0),
                      0,
                    )
                    return (
                      <KeywordPill
                        key={kw.id}
                        keywordId={kw.id}
                        taxonomy={taxonomy}
                        size="xs"
                        countText={`${sel}/${kw.nodes.length}`}
                        active={activeFilters.includes(kw.id)}
                        onClick={(id) => {
                          onToggleFilter(id)
                        }}
                        onHoverChange={onHoverKeyword}
                      />
                    )
                  })}
                </div>
              </div>
            )}

            {typeahead.nodes.length > 0 && (
              <div>
                <div className="mb-1 text-[10px] font-bold tracking-wider text-slate-400 uppercase">
                  Matching Talents (Click to Open Tooltip)
                </div>
                <div className="space-y-1">
                  {typeahead.nodes.map((node) => (
                    <button
                      key={node.id}
                      type="button"
                      onMouseEnter={() => onHoverNode(node.id)}
                      onMouseLeave={() => onHoverNode(null)}
                      onClick={() => {
                        onSelectNode(node.id)
                        setIsFocused(false)
                      }}
                      className="flex w-full items-center justify-between rounded-md px-2 py-1 text-left text-xs transition hover:bg-slate-800/80"
                    >
                      <span
                        className="font-semibold"
                        style={{ color: getNodeAccentColor(node, taxonomy) }}
                      >
                        {node.name}
                      </span>
                      <span className="text-[10px] text-slate-400 capitalize">
                        {pickedSet.has(node.id) ? '✓ In Build · ' : ''}
                        {node.branch} · {node.type.replaceAll('_', ' ')}
                      </span>
                    </button>
                  ))}
                </div>
              </div>
            )}
          </div>
        )}
      </div>

      {/* Active Filter Pill Bar (Only shown when 1+ filters are active) */}
      {activeFilters.length > 0 && (
        <div className="flex flex-wrap items-center gap-1.5 pt-0.5">
          <span className="mr-1 text-[11px] font-bold tracking-wider text-slate-400 uppercase">
            Filtered:
          </span>
          {activeFilters.map((fid) => (
            <KeywordPill
              key={fid}
              keywordId={fid}
              taxonomy={taxonomy}
              size="xs"
              removable
              onClick={onToggleFilter}
              onHoverChange={onHoverKeyword}
            />
          ))}
          <button
            type="button"
            onClick={onClearAllFilters}
            className="ml-auto rounded border border-slate-700 bg-slate-800/80 px-2 py-0.5 text-[11px] font-medium text-slate-300 transition hover:border-amber-400/50 hover:text-white"
          >
            Clear
          </button>
        </div>
      )}
    </div>
  )
}
