import { Marked, type Tokens } from 'marked'
import { slugify } from 'v0-cms'

const YOUTUBE_MARKER = /^\{\{youtube:([A-Za-z0-9_-]{11})\|(.+?)\}\}\s*$/gm

// Ids the post page already uses outside the body.
const RESERVED_IDS = ['author', 'author-heading', 'toc-heading']

export type PostHeading = { id: string; text: string; depth: 2 | 3 }

export type PostSegment =
  | { type: 'html'; html: string }
  | { type: 'youtube'; id: string; title: string }

type HeadingToken = Tokens.Heading & { id?: string }

const marked = new Marked({
  gfm: true,
  renderer: {
    heading(token: HeadingToken) {
      const id = token.id ? ` id="${token.id}"` : ''
      return `<h${token.depth}${id}>${this.parser.parseInline(token.tokens)}</h${token.depth}>\n`
    },
  },
})

function plainText(html: string) {
  const entities: Record<string, string> = { '&amp;': '&', '&lt;': '<', '&gt;': '>', '&quot;': '"', '&#39;': "'" }
  return html
    .replace(/<[^>]+>/g, '')
    .replace(/&(?:amp|lt|gt|quot|#39);/g, (entity) => entities[entity])
    .trim()
}

/** Renders a post body, giving its h2 and h3 headings unique ids that a table of contents can link to. */
export function parsePost(markdown: string): { segments: PostSegment[]; headings: PostHeading[] } {
  const segments: PostSegment[] = []
  const headings: PostHeading[] = []
  const usedIds = new Set(RESERVED_IDS)

  function uniqueId(text: string) {
    const base = slugify(text) || 'section'
    let id = base
    for (let n = 2; usedIds.has(id); n++) id = `${base}-${n}`
    usedIds.add(id)
    return id
  }

  function pushMarkdown(source: string) {
    if (!source.trim()) return
    const tokens = marked.lexer(source)
    for (const token of tokens) {
      if (token.type !== 'heading' || (token.depth !== 2 && token.depth !== 3)) continue
      const heading = token as HeadingToken
      const text = plainText(marked.Parser.parseInline(heading.tokens, marked.defaults))
      heading.id = uniqueId(text)
      headings.push({ id: heading.id, text, depth: token.depth })
    }
    segments.push({ type: 'html', html: marked.parser(tokens) })
  }

  let lastIndex = 0
  for (const match of markdown.matchAll(YOUTUBE_MARKER)) {
    pushMarkdown(markdown.slice(lastIndex, match.index))
    segments.push({ type: 'youtube', id: match[1], title: match[2].trim() })
    lastIndex = match.index + match[0].length
  }
  pushMarkdown(markdown.slice(lastIndex))

  return { segments, headings }
}
