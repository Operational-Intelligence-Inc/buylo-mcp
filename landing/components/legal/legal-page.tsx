import type { ReactNode } from 'react'
import { SiteFooter } from '@/components/landing/site-footer'
import { SiteHeader } from '@/components/landing/site-header'
import { COMPANY, LEGAL_EFFECTIVE_DATE } from '@/lib/company'

type LegalPageProps = {
  eyebrow: string
  title: string
  intro: ReactNode
  children: ReactNode
}

export function LegalPage({ eyebrow, title, intro, children }: LegalPageProps) {
  return (
    <>
      <SiteHeader />
      <main className="mx-auto max-w-6xl px-5 pt-10 pb-24">
        <div className="flex flex-col gap-12 lg:flex-row lg:gap-20">
          <header className="flex flex-col gap-5 lg:sticky lg:top-10 lg:w-80 lg:shrink-0 lg:self-start">
            <p className="font-mono text-xs tracking-[0.2em] text-muted-foreground uppercase">
              {eyebrow}
            </p>
            <h1 className="text-5xl leading-[0.95] font-extrabold tracking-tighter text-balance md:text-6xl">
              {title}
            </h1>
            <p className="font-mono text-[13px] text-muted-foreground">
              Effective {LEGAL_EFFECTIVE_DATE}
            </p>
          </header>

          <article className="flex max-w-2xl flex-col gap-10 border-t-2 border-foreground pt-8 lg:border-t-0 lg:pt-0">
            <div className="text-lg leading-relaxed text-pretty">{intro}</div>
            {children}
          </article>
        </div>
      </main>
      <SiteFooter />
    </>
  )
}

export function LegalSection({ title, children }: { title: string; children: ReactNode }) {
  return (
    <section className="flex flex-col gap-4 border-t border-dashed border-foreground/40 pt-8">
      <h2 className="text-2xl font-extrabold tracking-tight text-balance">{title}</h2>
      {children}
    </section>
  )
}

export function CompanyContactBlock() {
  return (
    <address className="flex flex-col gap-1 rounded-md border-2 border-foreground bg-card p-5 font-mono text-sm leading-relaxed not-italic">
      <span className="font-bold">{COMPANY.legalName}</span>
      <span>{COMPANY.street}</span>
      <span>{COMPANY.cityLine}</span>
      <a href={`mailto:${COMPANY.email}`} className="underline underline-offset-4">
        {COMPANY.email}
      </a>
      <a href={COMPANY.phoneHref} className="underline underline-offset-4">
        {COMPANY.phoneDisplay}
      </a>
    </address>
  )
}
