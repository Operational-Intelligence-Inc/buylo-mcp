import { ImageResponse } from 'next/og'
import { loadOgFonts, ogColors as colors, ogSize } from '@/lib/og'

export const alt = 'BuyLo — Your AI already shops. Now it saves.'
export const size = ogSize
export const contentType = 'image/png'

const headline = ['Your AI already shops.', 'Now it saves.']
const meta = ['BUYLO / COUPON MCP SERVER', 'CLAUDE · CHATGPT · CURSOR', 'PROMO CODES, ASKED FOR IN CHAT', 'GETBUYLO.COM']

export default async function Image() {
  const fonts = await loadOgFonts(headline.join('') + 'BuyLo', meta.join(''))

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
              flexDirection: 'column',
              fontFamily: 'Inter Tight',
              fontWeight: 800,
              fontSize: 96,
              lineHeight: 1,
              letterSpacing: -4,
              color: colors.foreground,
            }}
          >
            <span>{headline[0]}</span>
            <span style={{ color: colors.primary }}>{headline[1]}</span>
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
                {meta[2]}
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
              {meta[3]}
            </div>
          </div>
        </div>
      </div>
    ),
    { ...size, fonts },
  )
}
