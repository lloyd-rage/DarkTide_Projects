import type { MouseEvent } from 'react'
import { DAUNTLESS_TAXONOMY, type VaultTaxonomy } from '../design/taxonomy'

export interface KeywordPillProps {
  keywordId: string
  taxonomy?: VaultTaxonomy
  size?: 'xs' | 'sm' | 'md'
  /** Optional counter badge such as "3/14" or "5" */
  countText?: string
  /** Optional stat summary suffix inside Build Summary pills */
  statText?: string
  /** Highlights pill as currently active in the Filter Bar */
  active?: boolean
  /** Displays a trailing × affordance for active Filter Bar pills */
  removable?: boolean
  onClick?: (keywordId: string, event: MouseEvent<HTMLButtonElement>) => void
  onHoverChange?: (keywordId: string | null) => void
  title?: string
  className?: string
}

export function KeywordPill({
  keywordId,
  taxonomy = DAUNTLESS_TAXONOMY,
  size = 'sm',
  countText,
  statText,
  active = false,
  removable = false,
  onClick,
  onHoverChange,
  title,
  className = '',
}: KeywordPillProps) {
  const kw = taxonomy.keywordById[keywordId]
  const tokens = taxonomy.keywordTokens[keywordId]

  if (!kw || !tokens) {
    return (
      <span className="inline-flex items-center rounded-full border border-slate-700 bg-slate-800 px-2 py-0.5 text-xs text-slate-300">
        {keywordId}
      </span>
    )
  }

  const interactive = Boolean(onClick || onHoverChange || removable)
  const finishClass = `sv-finish-${tokens.finish}`
  const sizeClass = `sv-pill-${size}`

  return (
    <button
      type="button"
      style={tokens.pillVars}
      title={title ?? `${kw.label} (${kw.material}) — ${kw.definition}`}
      onClick={
        onClick
          ? (e) => {
              e.stopPropagation()
              onClick(keywordId, e)
            }
          : undefined
      }
      onMouseEnter={onHoverChange ? () => onHoverChange(keywordId) : undefined}
      onMouseLeave={onHoverChange ? () => onHoverChange(null) : undefined}
      className={[
        'sv-pill',
        sizeClass,
        finishClass,
        interactive ? 'sv-pill-interactive' : 'cursor-default',
        active ? 'sv-pill-active' : '',
        className,
      ]
        .filter(Boolean)
        .join(' ')}
    >
      {/* Quadrant indicator pip */}
      <span
        aria-hidden="true"
        className="inline-block h-1.5 w-1.5 shrink-0 rounded-full"
        style={{
          backgroundColor: tokens.light,
          boxShadow:
            kw.side === 'trigger' ? `0 0 6px ${tokens.hex}` : undefined,
        }}
      />

      <span className="truncate">{kw.label}</span>

      {statText && (
        <span className="rounded bg-black/45 px-1.5 py-0.2 text-[0.7rem] font-bold tracking-tight text-white/95">
          {statText}
        </span>
      )}

      {countText && (
        <span className="font-mono text-[0.68rem] font-bold text-white/85 opacity-90">
          {countText}
        </span>
      )}

      {removable && (
        <span
          aria-hidden="true"
          className="ml-0.5 inline-flex h-3.5 w-3.5 items-center justify-center rounded-full bg-black/40 text-[0.72rem] leading-none text-white/90 hover:bg-black/60"
        >
          ×
        </span>
      )}
    </button>
  )
}
