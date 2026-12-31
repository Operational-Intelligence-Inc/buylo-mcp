import { ImageResponse } from 'next/og'
import { getPublishedPosts } from '@/lib/cms'
import { loadOgFonts, ogColors as colors, ogSize } from '@/lib/og'

export const alt = 'BuyLo Blog — Notes on the coupon business.'
export const size = ogSize
export const contentType = 'image/png'

const headline = 'Notes on the coupon business'
const headlineWords = headline.split(' ')
const LATEST_TITLE_MAX = 56

function truncate(text: string, max: number) {
  if (text.length <= max) return text
  const cut = text.slice(0, max - 1)
  const lastSpace = cut.lastIndexOf(' ')
  return `${(lastSpace > 0 ? cut.slice(0, lastSpace) : cut).replace(/[\s,:;—-]+$/, '')}…`
}

export default async function Image() {
  const posts = await getPublishedPosts()
  const latest = posts[0] ? truncate(posts[0].title, LATEST_TITLE_MAX) : null

  const meta = [
    'BUYLO / BLOG',
    `${posts.length} ${posts.length === 1 ? 'POST' : 'POSTS'}`,
    'LATEST',
    'COUPONS · AFFILIATES · AI SHOPPING',
    'GETBUYLO.COM/BLOG',
  ]
  const fonts = await loadOgFonts(`${headline}.BuyLo${latest ?? ''}`, meta.join(''))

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

          <div style={{ display: 'flex', flexDirection: 'column', gap: 28 }}>
            <div
              style={{
                display: 'flex',
                fontFamily: 'Inter Tight',
                fontWeight: 800,
                fontSize: 92,
                lineHeight: 0.95,
                letterSpacing: -4,
                color: colors.foreground,
                maxWidth: 940,
                flexWrap: 'wrap',
                columnGap: 22,
              }}
            >
              {headlineWords.map((word, index) =>
                index === headlineWords.length - 1 ? (
                  <div key={word} style={{ display: 'flex' }}>
                    <span>{word}</span>
                    <span style={{ color: colors.primary }}>.</span>
                  </div>
                ) : (
                  <span key={word}>{word}</span>
                ),
              )}
            </div>

            {latest && (
              <div style={{ display: 'flex', alignItems: 'center', gap: 16 }}>
                <span
                  style={{
                    display: 'flex',
                    fontFamily: 'Space Mono',
                    fontSize: 18,
                    letterSpacing: 2,
                    color: colors.primary,
                    border: `2px solid ${colors.primary}`,
                    borderRadius: 4,
                    padding: '4px 10px',
                  }}
                >
                  {meta[2]}
                </span>
                <span
                  style={{
                    fontFamily: 'Inter Tight',
                    fontWeight: 800,
                    fontSize: 28,
                    letterSpacing: -0.5,
                    color: colors.muted,
                  }}
                >
                  {latest}
                </span>
              </div>
            )}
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
              <span style={{ fontFamily: 'Space Mono', fontSize: 20, letterSpacing: 2, color: colors.muted }}>
                {meta[3]}
              </span>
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
              {meta[4]}
            </div>
          </div>
        </div>
      </div>
    ),
    { ...size, fonts },
  )
}
