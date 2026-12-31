import type { Metadata } from 'next'

export const SITE_URL = 'https://www.getbuylo.com'
export const SITE_NAME = 'BuyLo'
export const HOME_TITLE = 'BuyLo — Your AI already shops. Now it saves.'
export const HOME_DESCRIPTION =
  'BuyLo is a coupon MCP server for Claude, ChatGPT and Cursor. Your assistant looks up recently seen promo codes for the store you ask about.'

type PageMetadataInput = {
  /** Page title without the brand suffix; the root layout template appends " | BuyLo". Omit for the home page. */
  title?: string
  /** Title shown in link previews; defaults to the full document title. */
  socialTitle?: string
  description: string
  path: string
  article?: { publishedTime?: string; authors?: string[] }
}

// Next.js replaces (rather than merges) a parent's openGraph/twitter objects, so
// every page builds complete social metadata to avoid inheriting the home page's
// og:url and og:title.
export function pageMetadata({
  title,
  socialTitle,
  description,
  path,
  article,
}: PageMetadataInput): Metadata {
  const fullTitle = title ? `${title} | ${SITE_NAME}` : HOME_TITLE
  const shareTitle = socialTitle ?? fullTitle

  return {
    ...(title ? { title } : {}),
    description,
    alternates: { canonical: path },
    openGraph: {
      title: shareTitle,
      description,
      url: path,
      siteName: SITE_NAME,
      locale: 'en_US',
      ...(article
        ? { type: 'article', publishedTime: article.publishedTime, authors: article.authors }
        : { type: 'website' }),
    },
    twitter: {
      card: 'summary_large_image',
      title: shareTitle,
      description,
    },
  }
}
