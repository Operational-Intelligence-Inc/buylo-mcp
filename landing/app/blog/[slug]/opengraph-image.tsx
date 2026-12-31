import { ImageResponse } from 'next/og'
import { cms, getPublishedPosts } from '@/lib/cms'
import { loadOgFonts, ogColors as colors, ogSize } from '@/lib/og'

export const alt = 'BuyLo blog post'
export const size = ogSize
export const contentType = 'image/png'

export async function generateStaticParams() {
  const posts = await getPublishedPosts()
  return posts.map((post) => ({ slug: post.slug }))
}

function formatDate(date: string) {
  return new Date(`${date}T00:00:00Z`).toLocaleDateString('en-US', {
    year: 'numeric',
    month: 'short',
    day: 'numeric',
    timeZone: 'UTC',
  })
}

export default async function Image({ params }: { params: Promise<{ slug: string }> }) {
  const { slug } = await params
  const post = await cms.getEntry('blog', slug)
  const title = post?.title ?? 'BuyLo Blog'
  const authorEntry = post?.data.author ? await cms.getEntry('authors', post.data.author) : null
  const meta = [
    'BUYLO / BLOG',
    post?.data.date ? formatDate(String(post.data.date)).toUpperCase() : '',
    authorEntry ? `BY ${String(authorEntry.data.name).toUpperCase()}` : '',
    'GETBUYLO.COM',
  ]

  const fonts = await loadOgFonts(title + 'BuyLo', meta.join(''))

  const titleSize = title.length > 80 ? 60 : title.length > 50 ? 70 : 84

  return new ImageResponse(
    (
      <div
        style={{
          width: '100%',
          height: '100%',
          display: 'flex',
          backgroundColor: colors.background,
          padding: 40,
        }}
      >
        <div
          style={{
            flex: 1,
            display: 'flex',
            flexDirection: 'column',
            justifyContent: 'space-between',
            backgroundColor: colors.card,
            border: `4px solid ${colors.foreground}`,
            borderRadius: 8,
            boxShadow: `12px 12px 0 ${colors.foreground}`,
            padding: '48px 56px',
          }}
        >
          <div
            style={{
              display: 'flex',
              justifyContent: 'space-between',
              alignItems: 'center',
              fontFamily: 'Space Mono',
              fontSize: 22,
              letterSpacing: 3,
              color: colors.muted,
            }}
          >
            <span>{meta[0]}</span>
            <span>{meta[1]}</span>
          </div>

          <div
            style={{
              display: 'flex',
              fontFamily: 'Inter Tight',
              fontWeight: 800,
              fontSize: titleSize,
              lineHeight: 1,
              letterSpacing: -3,
              color: colors.foreground,
            }}
          >
            {title}
          </div>

          <div
            style={{
              display: 'flex',
              justifyContent: 'space-between',
              alignItems: 'center',
              borderTop: `4px solid ${colors.foreground}`,
              paddingTop: 24,
            }}
          >
            <div style={{ display: 'flex', alignItems: 'center', gap: 16 }}>
              <div
                style={{
                  display: 'flex',
                  fontFamily: 'Inter Tight',
                  fontWeight: 800,
                  fontSize: 40,
                  letterSpacing: -1.5,
                  lineHeight: 1,
                  color: colors.foreground,
                }}
              >
                <span>Buy</span>
                <span style={{ color: colors.primary }}>Lo</span>
              </div>
              {meta[2] ? (
                <span style={{ fontFamily: 'Space Mono', fontSize: 20, letterSpacing: 2, color: colors.muted }}>
                  {meta[2]}
                </span>
              ) : null}
            </div>
            <div
              style={{
                display: 'flex',
                fontFamily: 'Space Mono',
                fontSize: 20,
                letterSpacing: 2,
                color: colors.card,
                backgroundColor: colors.primary,
                padding: '10px 18px',
                borderRadius: 4,
              }}
            >
              {meta[3]}
            </div>
          </div>
        </div>
      </div>
    ),
    { ...size, fonts },
  )
}
