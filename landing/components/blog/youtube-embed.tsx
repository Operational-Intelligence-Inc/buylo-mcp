type YouTubeEmbedProps = {
  id: string
  title: string
}

export function YouTubeEmbed({ id, title }: YouTubeEmbedProps) {
  return (
    <figure className="flex flex-col gap-3">
      <div className="relative aspect-video w-full overflow-hidden border-2 border-foreground bg-muted">
        <iframe
          src={`https://www.youtube-nocookie.com/embed/${id}?rel=0`}
          title={title}
          loading="lazy"
          allow="accelerometer; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share"
          referrerPolicy="strict-origin-when-cross-origin"
          allowFullScreen
          className="absolute inset-0 h-full w-full"
        />
      </div>
      <figcaption className="font-mono text-[13px] leading-relaxed text-muted-foreground">
        {'MegaLag, '}
        <a
          href={`https://www.youtube.com/watch?v=${id}`}
          target="_blank"
          rel="noopener noreferrer"
          className="underline underline-offset-4 hover:text-foreground"
        >
          {`"${title}"`}
        </a>
      </figcaption>
    </figure>
  )
}
