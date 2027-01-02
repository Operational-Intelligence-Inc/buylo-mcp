import { YouTubeEmbed } from '@/components/blog/youtube-embed'
import type { PostSegment } from '@/lib/post-content'

export function PostBody({ segments }: { segments: PostSegment[] }) {
  return (
    <div className="flex max-w-2xl flex-col gap-10">
      {segments.map((segment, index) =>
        segment.type === 'youtube' ? (
          <YouTubeEmbed key={`${segment.id}-${index}`} id={segment.id} title={segment.title} />
        ) : (
          <div
            key={index}
            className="prose-buylo prose prose-lg max-w-none [&>*:first-child]:mt-0 [&>*:last-child]:mb-0"
            dangerouslySetInnerHTML={{ __html: segment.html }}
          />
        ),
      )}
    </div>
  )
}
