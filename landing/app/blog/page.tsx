import type { Metadata } from 'next'
import { formatDate } from 'v0-cms/react'
import { SiteFooter } from '@/components/landing/site-footer'
import { SiteHeader } from '@/components/landing/site-header'
import { getPublishedPosts } from '@/lib/cms'
import { pageMetadata } from '@/lib/seo'

export const metadata: Metadata = pageMetadata({
  title: 'Blog',
  description:
    'Notes from the BuyLo team on coupons, affiliate marketing, browser extensions and AI-assisted shopping, and how promo codes really get found.',
  path: '/blog',
})

export default async function BlogIndexPage() {
  const posts = await getPublishedPosts()

  return (
    <>
      <SiteHeader />
      <main className="mx-auto flex max-w-6xl flex-col gap-12 px-5 pt-10 pb-24">
        <header className="flex flex-col gap-5">
          <p className="font-mono text-xs tracking-[0.2em] text-muted-foreground uppercase">Blog</p>
          <h1 className="max-w-3xl text-5xl leading-[0.95] font-extrabold tracking-tighter text-balance md:text-7xl">
            Notes on the coupon business<span className="text-primary">.</span>
          </h1>
        </header>

        <ul className="flex flex-col border-t-2 border-foreground">
          {posts.map((post) => (
            <li key={post.slug} className="border-b border-dashed border-foreground/40">
              <a
                href={`/blog/${post.slug}`}
                className="group flex flex-col gap-3 py-8 md:flex-row md:items-baseline md:gap-12"
              >
                {post.data.date && (
                  <time
                    dateTime={post.data.date}
                    className="shrink-0 font-mono text-[13px] text-muted-foreground md:w-44"
                  >
                    {formatDate(post.data.date)}
                  </time>
                )}
                <div className="flex flex-col gap-2">
                  <h2 className="text-2xl font-extrabold tracking-tight text-balance underline-offset-4 group-hover:underline md:text-3xl">
                    {post.title}
                  </h2>
                  {post.data.description && (
                    <p className="max-w-2xl leading-relaxed text-pretty text-muted-foreground">
                      {post.data.description}
                    </p>
                  )}
                </div>
              </a>
            </li>
          ))}
        </ul>
      </main>
      <SiteFooter />
    </>
  )
}
