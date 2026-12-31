import { NextResponse, type NextRequest } from 'next/server'
import { GTM_ID, TAG_GATEWAY_PATH } from './lib/analytics'

const GATEWAY_ORIGIN = 'https://fps.goog'

export function proxy(request: NextRequest) {
  const { pathname } = request.nextUrl
  if (pathname !== TAG_GATEWAY_PATH && !pathname.startsWith(`${TAG_GATEWAY_PATH}/`)) {
    return NextResponse.next()
  }

  const destination = new URL(
    `${request.nextUrl.pathname}${request.nextUrl.search}`,
    GATEWAY_ORIGIN,
  )

  const headers = new Headers(request.headers)
  headers.set('X-Gtg-Tag-Id', GTM_ID)

  // Vercel supplies visitor geolocation as x-vercel-ip-* headers; Google tag
  // gateway expects them in its own X-Forwarded-* format.
  const country = request.headers.get('x-vercel-ip-country')
  const region = request.headers.get('x-vercel-ip-country-region')
  const city = request.headers.get('x-vercel-ip-city')
  const latitude = request.headers.get('x-vercel-ip-latitude')
  const longitude = request.headers.get('x-vercel-ip-longitude')

  if (country) {
    headers.set('X-Forwarded-Country', country)
    if (region) {
      headers.set('X-Forwarded-Region', region)
      headers.set('X-Forwarded-CountryRegion', `${country}-${region}`)
    }
  }
  if (latitude && longitude) {
    const cityName = city ? decodeURIComponent(city) : ''
    headers.set('X-Forwarded-Geolocation', `latlong=${latitude},${longitude};city=${cityName}`)
  }

  return NextResponse.rewrite(destination, { request: { headers } })
}

// Next.js parses the matcher statically, so it must be a literal that mirrors TAG_GATEWAY_PATH.
export const config = {
  matcher: ['/metrics/:path*'],
}
