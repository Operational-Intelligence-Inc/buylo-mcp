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

  return NextResponse.rewrite(destination, { request: { headers } })
}

// Next.js parses the matcher statically, so it must be a literal that mirrors TAG_GATEWAY_PATH.
export const config = {
  matcher: ['/metrics/:path*'],
}
