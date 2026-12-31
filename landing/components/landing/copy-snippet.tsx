'use client'

import { useState } from 'react'

export function CopySnippet({ text }: { text: string }) {
  const [copied, setCopied] = useState(false)

  async function handleCopy() {
    try {
      await navigator.clipboard.writeText(text)
      setCopied(true)
      setTimeout(() => setCopied(false), 1600)
    } catch {
      setCopied(false)
    }
  }

  return (
    <div className="flex items-center justify-between gap-4 bg-secondary p-4 font-mono text-sm leading-relaxed text-secondary-foreground md:max-w-xl">
      <code className="min-w-0 break-all">{text}</code>
      <button
        type="button"
        onClick={handleCopy}
        className="shrink-0 rounded-sm bg-primary px-3 py-2 font-sans text-xs font-bold text-primary-foreground focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-card"
      >
        <span aria-live="polite">{copied ? 'Copied' : 'Copy'}</span>
      </button>
    </div>
  )
}
