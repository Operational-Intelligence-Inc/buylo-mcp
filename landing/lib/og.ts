export const ogSize = { width: 1200, height: 630 }

export const ogColors = {
  background: '#dce2de',
  foreground: '#111413',
  card: '#fbfbf8',
  primary: '#d1126f',
  muted: '#4c5751',
}

export async function loadGoogleFont(family: string, weight: number, text: string) {
  const url = `https://fonts.googleapis.com/css2?family=${family}:wght@${weight}&text=${encodeURIComponent(text)}`
  try {
    const css = await (await fetch(url)).text()
    const src = css.match(/src: url\((.+?)\) format\('(opentype|truetype)'\)/)
    if (!src) return null
    const response = await fetch(src[1])
    return response.ok ? await response.arrayBuffer() : null
  } catch {
    return null
  }
}

export async function loadOgFonts(headingText: string, monoText: string) {
  const [headingFont, monoFont] = await Promise.all([
    loadGoogleFont('Inter+Tight', 800, headingText),
    loadGoogleFont('Space+Mono', 700, monoText),
  ])

  return [
    headingFont && { name: 'Inter Tight', data: headingFont, weight: 800 as const, style: 'normal' as const },
    monoFont && { name: 'Space Mono', data: monoFont, weight: 700 as const, style: 'normal' as const },
  ].filter((font) => font !== null)
}
