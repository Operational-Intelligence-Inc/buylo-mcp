import type { Metadata } from 'next'
import { ContactForm } from '@/components/contact/contact-form'
import { SiteFooter } from '@/components/landing/site-footer'
import { SiteHeader } from '@/components/landing/site-header'
import { COMPANY } from '@/lib/company'
import { pageMetadata } from '@/lib/seo'

export const metadata: Metadata = pageMetadata({
  title: 'Contact',
  description:
    'Questions about BuyLo, a store we are missing, a promo code that did not work, or a partnership? Send the team a note and we will get back to you.',
  path: '/contact',
})

export default function ContactPage() {
  return (
    <>
      <SiteHeader />
      <main className="mx-auto max-w-6xl px-5 pt-10 pb-24">
        <div className="flex flex-col gap-12 lg:flex-row lg:gap-20">
          <header className="flex flex-col gap-5 lg:w-96 lg:shrink-0">
            <p className="font-mono text-xs tracking-[0.2em] text-muted-foreground uppercase">
              Contact
            </p>
            <h1 className="text-5xl leading-[0.95] font-extrabold tracking-tighter text-balance md:text-6xl">
              Let&apos;s talk about <span className="highlight">BuyLo.</span>
            </h1>
            <p className="text-lg leading-relaxed text-pretty text-muted-foreground">
              Questions about setup, a store we are missing, a code that did not work, or a
              partnership? Send us a note and we will get back to you.
            </p>
            <address className="mt-4 flex flex-col gap-1 font-mono text-[13px] leading-relaxed text-muted-foreground not-italic">
              <span>{COMPANY.legalName}</span>
              <span>{COMPANY.street}</span>
              <span>{COMPANY.cityLine}</span>
            </address>
          </header>

          <section
            aria-labelledby="contact-form-heading"
            className="flex flex-1 flex-col gap-6 rounded-md border-2 border-foreground bg-background p-6 md:p-8"
          >
            <div className="flex flex-col gap-2">
              <h2 id="contact-form-heading" className="text-2xl font-extrabold tracking-tight">
                Send a message
              </h2>
              <p className="text-sm leading-relaxed text-muted-foreground">
                All fields are required.
              </p>
            </div>
            <ContactForm />
          </section>
        </div>
      </main>
      <SiteFooter />
    </>
  )
}
