'use client'

import { useId, useState } from 'react'
import { ArrowUpRight, Plug } from 'lucide-react'
import { CopySnippet } from './copy-snippet'
import { PLATFORMS } from './platform-instructions'

function PlatformIcon({ id }: { id: string }) {
  if (id === 'other') {
    return <Plug aria-hidden="true" className="size-4 shrink-0" />
  }
  // Masking the monochrome logo lets it follow currentColor when the button inverts.
  const url = `url(/platforms/${id}.svg)`
  return (
    <span
      aria-hidden="true"
      className="size-4 shrink-0 bg-current"
      style={{ maskImage: url, WebkitMaskImage: url, maskSize: 'contain', maskRepeat: 'no-repeat', maskPosition: 'center' }}
    />
  )
}

function renderEmphasis(text: string) {
  return text.split(/(\*\*[^*]+\*\*)/g).map((part, index) =>
    part.startsWith('**') && part.endsWith('**') ? (
      <strong key={index} className="font-bold text-foreground">
        {part.slice(2, -2)}
      </strong>
    ) : (
      part
    ),
  )
}

export function PlatformHelp() {
  const [selectedId, setSelectedId] = useState<string | null>(null)
  const panelId = useId()
  const selected = PLATFORMS.find((platform) => platform.id === selectedId)

  return (
    <div className="flex flex-col gap-5 border-t border-foreground/20 pt-8">
      <div className="flex flex-col gap-1.5">
        <h3 className="text-lg font-bold tracking-tight">{'Didn’t work? Add it by hand.'}</h3>
        <p className="max-w-[60ch] text-pretty text-muted-foreground">
          Some chat apps can’t add connectors on their own. Pick yours for the exact steps.
        </p>
      </div>

      <div className="flex flex-wrap gap-2" role="group" aria-label="AI platform">
        {PLATFORMS.map((platform) => {
          const isSelected = platform.id === selectedId
          return (
            <button
              key={platform.id}
              type="button"
              aria-expanded={isSelected}
              aria-controls={panelId}
              onClick={() => setSelectedId(isSelected ? null : platform.id)}
              className="inline-flex items-center gap-2 rounded-sm border-2 border-foreground px-3 py-1.5 text-sm font-bold transition-colors hover:bg-foreground hover:text-background focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-foreground aria-expanded:bg-foreground aria-expanded:text-background"
            >
              <PlatformIcon id={platform.id} />
              {platform.name}
            </button>
          )
        })}
      </div>

      <div id={panelId} aria-live="polite">
        {selected ? (
          <div className="flex flex-col gap-4 bg-card p-5 text-card-foreground md:p-6">
            <p className="font-mono text-xs tracking-[0.14em] text-muted-foreground uppercase">
              {selected.name}
              {selected.note ? ` · ${selected.note}` : ''}
            </p>
            <ol className="flex list-decimal flex-col gap-2 pl-5 leading-relaxed text-muted-foreground marker:font-mono marker:text-foreground">
              {selected.steps.map((step) => (
                <li key={step}>{renderEmphasis(step)}</li>
              ))}
            </ol>
            {selected.command ? <CopySnippet text={selected.command} /> : null}
            {selected.docs ? (
              <a
                href={selected.docs.href}
                target="_blank"
                rel="noopener noreferrer"
                className="inline-flex w-fit items-center gap-1 text-sm font-bold underline underline-offset-4 hover:no-underline"
              >
                {selected.docs.label}
                <ArrowUpRight aria-hidden="true" className="size-4" />
                <span className="sr-only">(opens in a new tab)</span>
              </a>
            ) : null}
          </div>
        ) : null}
      </div>
    </div>
  )
}
