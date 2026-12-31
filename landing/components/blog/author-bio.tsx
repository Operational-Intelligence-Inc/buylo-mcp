export type Author = {
  slug: string
  name: string
  role?: string
  bio?: string
  avatar?: string
  url?: string
}

function AuthorAvatar({ author, size }: { author: Author; size: 'sm' | 'lg' }) {
  const dimension = size === 'sm' ? 'size-9 text-sm' : 'size-14 text-xl'
  if (author.avatar) {
    return (
      // eslint-disable-next-line @next/next/no-img-element
      <img
        src={author.avatar}
        alt={size === 'lg' ? `Photo of ${author.name}` : ''}
        width={size === 'sm' ? 36 : 56}
        height={size === 'sm' ? 36 : 56}
        className={`${dimension} shrink-0 rounded-full border-2 border-foreground object-cover`}
      />
    )
  }
  return (
    <span
      aria-hidden="true"
      className={`${dimension} flex shrink-0 items-center justify-center rounded-full border-2 border-foreground bg-primary font-extrabold text-primary-foreground`}
    >
      {author.name.charAt(0)}
    </span>
  )
}

export function AuthorByline({ author }: { author: Author }) {
  return (
    <span className="flex items-center gap-3">
      <AuthorAvatar author={author} size="sm" />
      <span className="flex flex-col leading-tight">
        <a href="#author" rel="author" className="font-sans text-sm font-bold text-foreground hover:underline">
          {author.name}
        </a>
        {author.role && <span>{author.role}</span>}
      </span>
    </span>
  )
}

export function AuthorBio({ author }: { author: Author }) {
  return (
    <section
      id="author"
      aria-labelledby="author-heading"
      className="flex max-w-2xl gap-5 border-t-2 border-foreground pt-8"
    >
      <AuthorAvatar author={author} size="lg" />
      <div className="flex flex-col gap-2">
        <p className="font-mono text-xs tracking-[0.14em] text-muted-foreground uppercase">Written by</p>
        <h2 id="author-heading" className="text-xl font-extrabold tracking-tight">
          {author.url ? (
            <a href={author.url} rel="author" className="underline-offset-4 hover:underline">
              {author.name}
            </a>
          ) : (
            author.name
          )}
        </h2>
        {author.role && <p className="text-sm text-muted-foreground">{author.role}</p>}
        {author.bio && <p className="leading-relaxed text-pretty">{author.bio}</p>}
      </div>
    </section>
  )
}
