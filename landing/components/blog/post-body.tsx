import { Content } from 'v0-cms/react'
import { YouTubeEmbed } from '@/components/blog/youtube-embed'

const YOUTUBE_MARKER = /^\{\{youtube:([A-Za-z0-9_-]{11})\|(.+?)\}\}\s*$/gm

type Segment =
  | { type: 'markdown'; markdown: string }
  | { type: 'youtube'; id: string; title: string }

function splitBody(markdown: string): Segment[] {
  const segments: Segment[] = []
  let lastIndex = 0
  for (const match of markdown.matchAll(YOUTUBE_MARKER)) {
    const before = markdown.slice(lastIndex, match.index)
    if (before.trim()) segments.push({ type: 'markdown', markdown: before })
    segments.push({ type: 'youtube', id: match[1], title: match[2].trim() })
    lastIndex = (match.index ?? 0) + match[0].length
  }
  const rest = markdown.slice(lastIndex)
  if (rest.trim()) segments.push({ type: 'markdown', markdown: rest })
  return segments
}

export function PostBody({ markdown }: { markdown: string }) {
  return (
    <div className="flex max-w-2xl flex-col gap-10">
      {splitBody(markdown).map((segment, index) =>
        segment.type === 'youtube' ? (
          <YouTubeEmbed key={`${segment.id}-${index}`} id={segment.id} title={segment.title} />
        ) : (
          <Content
            key={index}
            markdown={segment.markdown}
            className="prose-buylo prose prose-lg max-w-none [&>*:first-child]:mt-0 [&>*:last-child]:mb-0"
          />
        ),
      )}
    </div>
  )
}
