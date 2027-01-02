'use client'

import { useEffect, useState } from 'react'
import type { PostHeading } from '@/lib/post-content'

// A heading counts as current once it scrolls up to just below the sticky site header.
const ACTIVE_LINE_PX = 140

export function TableOfContents({ headings }: { headings: PostHeading[] }) {
  const [activeId, setActiveId] = useState<string | null>(null)

  useEffect(() => {
    let frame = 0

    function update() {
      frame = 0
      let current: string | null = null
      for (const { id } of headings) {
        const element = document.getElementById(id)
        if (!element || element.getBoundingClientRect().top > ACTIVE_LINE_PX) break
        current = id
      }
      setActiveId(current)
    }

    function schedule() {
      if (!frame) frame = requestAnimationFrame(update)
    }

    update()
    window.addEventListener('scroll', schedule, { passive: true })
    window.addEventListener('resize', schedule)
    return () => {
      cancelAnimationFrame(frame)
      window.removeEventListener('scroll', schedule)
      window.removeEventListener('resize', schedule)
    }
  }, [headings])

  return (
    <nav
      aria-labelledby="toc-heading"
      className="sticky top-32 flex max-h-[calc(100vh-9rem)] flex-col gap-4 overflow-y-auto"
    >
      <p id="toc-heading" className="font-mono text-xs tracking-[0.14em] text-muted-foreground uppercase">
        On this page
      </p>
      <ul className="flex flex-col border-l-2 border-foreground/20">
        {headings.map(({ id, text, depth }) => (
          <li key={id}>
            <a
              href={`#${id}`}
              aria-current={id === activeId ? 'location' : undefined}
              className={`-ml-0.5 block border-l-2 border-transparent py-1.5 text-sm leading-snug font-medium text-pretty text-muted-foreground transition-colors hover:text-foreground focus-visible:outline-2 focus-visible:-outline-offset-2 focus-visible:outline-ring aria-[current]:border-primary aria-[current]:text-foreground ${depth === 3 ? 'pl-8' : 'pl-4'}`}
            >
              {text}
            </a>
          </li>
        ))}
      </ul>
    </nav>
  )
}
