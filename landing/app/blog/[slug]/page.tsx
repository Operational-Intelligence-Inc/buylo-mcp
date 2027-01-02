import type { Metadata } from 'next'
import { notFound } from 'next/navigation'
import { formatDate } from 'v0-cms/react'
import { type Author, AuthorBio, AuthorByline } from '@/components/blog/author-bio'
import { PostBody } from '@/components/blog/post-body'
import { PostCta } from '@/components/blog/post-cta'
import { TableOfContents } from '@/components/blog/table-of-contents'
import { SiteFooter } from '@/components/landing/site-footer'
import { SiteHeader } from '@/components/landing/site-header'
import { cms, getPublishedPosts } from '@/lib/cms'
import { parsePost } from '@/lib/post-content'
import { pageMetadata, SITE_URL } from '@/lib/seo'

export const dynamicParams = false

type PostPageProps = { params: Promise<{ slug: string }> }

async function getPost(slug: string) {
  const post = await cms.getEntry('blog', slug)
  if (!post || post.data.status !== 'published') return null
  return post
}

async function getAuthor(slug: string | undefined): Promise<(Author & { sameAs?: string[] }) | null> {
  if (!slug) return null
  const entry = await cms.getEntry('authors', slug)
  if (!entry) return null
  return { slug: entry.slug, ...entry.data }
}

export async function generateStaticParams() {
  const posts = await getPublishedPosts()
  return posts.map((post) => ({ slug: post.slug }))
}

export async function generateMetadata({ params }: PostPageProps): Promise<Metadata> {
  const post = await getPost((await params).slug)
  if (!post) return {}
  const author = await getAuthor(post.data.author)
  return {
    ...pageMetadata({
      title: post.data.seoTitle ?? post.title,
      socialTitle: post.title,
      description: post.data.description ?? '',
      path: `/blog/${post.slug}`,
      article: {
        publishedTime: post.data.date,
        authors: author ? [author.name] : undefined,
      },
    }),
    authors: author ? [{ name: author.name, url: author.url }] : undefined,
  }
}

export default async function PostPage({ params }: PostPageProps) {
  const post = await getPost((await params).slug)
  if (!post) notFound()
  const author = await getAuthor(post.data.author)

  const { segments, headings } = parsePost(post.body)

  const postUrl = `${SITE_URL}/blog/${post.slug}`
  const organizationId = `${SITE_URL}/#organization`

  const jsonLd = {
    '@context': 'https://schema.org',
    '@graph': [
      {
        '@type': 'Organization',
        '@id': organizationId,
        name: 'BuyLo',
        url: SITE_URL,
        logo: { '@type': 'ImageObject', url: `${SITE_URL}/apple-icon.png`, width: 180, height: 180 },
      },
      {
        '@type': 'BlogPosting',
        '@id': `${postUrl}#article`,
        headline: post.title,
        description: post.data.description,
        url: postUrl,
        mainEntityOfPage: { '@type': 'WebPage', '@id': postUrl },
        inLanguage: 'en',
        datePublished: post.data.date,
        dateModified: post.data.date,
        image: post.data.image ? new URL(post.data.image, SITE_URL).href : `${postUrl}/opengraph-image`,
        keywords: post.data.tags?.length ? post.data.tags.join(', ') : undefined,
        articleSection: post.data.tags?.[0],
        author: author
          ? {
              '@type': 'Person',
              name: author.name,
              jobTitle: author.role,
              url: author.url,
              image: author.avatar ? new URL(author.avatar, SITE_URL).href : undefined,
              sameAs: author.sameAs,
            }
          : { '@id': organizationId },
        publisher: { '@id': organizationId },
        isPartOf: { '@type': 'Blog', '@id': `${SITE_URL}/blog`, name: 'BuyLo Blog', publisher: { '@id': organizationId } },
      },
      {
        '@type': 'BreadcrumbList',
        itemListElement: [
          { '@type': 'ListItem', position: 1, name: 'Home', item: SITE_URL },
          { '@type': 'ListItem', position: 2, name: 'Blog', item: `${SITE_URL}/blog` },
          { '@type': 'ListItem', position: 3, name: post.title, item: postUrl },
        ],
      },
    ],
  }

  return (
    <>
      <script
        type="application/ld+json"
        dangerouslySetInnerHTML={{ __html: JSON.stringify(jsonLd).replace(/</g, '\\u003c') }}
      />
      <SiteHeader />
      <main className="mx-auto max-w-6xl px-5 pt-10 pb-24">
        <article className="flex flex-col gap-12">
          <header className="flex max-w-4xl flex-col gap-6">
            <a
              href="/blog"
              className="font-mono text-xs tracking-[0.2em] text-muted-foreground uppercase underline-offset-4 hover:underline"
            >
              {'<- Blog'}
            </a>
            <h1 className="text-4xl leading-[0.95] font-extrabold tracking-tighter text-balance md:text-6xl">
              {post.title}
            </h1>
            {post.data.description && (
              <p className="max-w-2xl text-lg leading-relaxed text-pretty text-muted-foreground">
                {post.data.description}
              </p>
            )}
            <div className="flex flex-wrap items-center gap-x-6 gap-y-3 border-t-2 border-foreground pt-4 font-mono text-[13px] text-muted-foreground">
              {author && <AuthorByline author={author} />}
              {post.data.date && <time dateTime={post.data.date}>{formatDate(post.data.date)}</time>}
            </div>
          </header>

          <div className="lg:grid lg:grid-cols-[minmax(0,42rem)_minmax(0,1fr)] lg:gap-x-16">
            <div className="flex min-w-0 flex-col gap-12">
              <PostCta />

              <PostBody segments={segments} />

              {author && <AuthorBio author={author} />}
            </div>

            {headings.length > 1 && (
              <div className="ml-auto hidden w-full max-w-xs lg:block">
                <TableOfContents headings={headings} />
              </div>
            )}
          </div>
        </article>
      </main>
      <SiteFooter />
    </>
  )
}
