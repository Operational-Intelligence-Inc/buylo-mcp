import type { Metadata } from 'next'
import { Comparison } from '@/components/landing/comparison'
import { FinePrint } from '@/components/landing/fine-print'
import { Hero } from '@/components/landing/hero'
import { InstallCta } from '@/components/landing/install-cta'
import { SiteFooter } from '@/components/landing/site-footer'
import { SiteHeader } from '@/components/landing/site-header'
import { HOME_DESCRIPTION, pageMetadata, SITE_URL } from '@/lib/seo'

const ORGANIZATION_ID = `${SITE_URL}/#organization`

export const metadata: Metadata = pageMetadata({ description: HOME_DESCRIPTION, path: '/' })

const jsonLd = {
  '@context': 'https://schema.org',
  '@graph': [
    {
      '@type': 'Organization',
      '@id': ORGANIZATION_ID,
      name: 'BuyLo',
      url: SITE_URL,
      logo: { '@type': 'ImageObject', url: `${SITE_URL}/apple-icon.png`, width: 180, height: 180 },
    },
    {
      '@type': 'WebSite',
      '@id': `${SITE_URL}/#website`,
      name: 'BuyLo',
      url: SITE_URL,
      inLanguage: 'en',
      publisher: { '@id': ORGANIZATION_ID },
    },
    {
      '@type': 'SoftwareApplication',
      '@id': `${SITE_URL}/#software`,
      name: 'BuyLo',
      url: SITE_URL,
      description: HOME_DESCRIPTION,
      applicationCategory: 'UtilitiesApplication',
      applicationSubCategory: 'MCP server',
      operatingSystem: 'Any',
      image: `${SITE_URL}/opengraph-image`,
      publisher: { '@id': ORGANIZATION_ID },
    },
  ],
}

export default function Page() {
  return (
    <>
      <script
        type="application/ld+json"
        dangerouslySetInnerHTML={{ __html: JSON.stringify(jsonLd).replace(/</g, '\\u003c') }}
      />
      <SiteHeader />
      <main>
        <Hero />
        <FinePrint />
        <Comparison />
        <InstallCta />
      </main>
      <SiteFooter />
    </>
  )
}
