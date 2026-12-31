import { COMPANY } from '@/lib/company'
import { GITHUB_URL, GitHubIcon } from './github-icon'

type FooterLink = { label: string; href: string; external?: boolean; icon?: boolean }

const COLUMNS: { title: string; links: FooterLink[] }[] = [
  {
    title: 'Product',
    links: [
      { label: 'How it works', href: '/#how' },
      { label: 'Compare', href: '/#compare' },
      { label: 'Install', href: '/#install' },
    ],
  },
  {
    title: 'Company',
    links: [
      { label: 'Blog', href: '/blog' },
      { label: 'Contact', href: '/contact' },
      { label: 'Privacy', href: '/privacy' },
      { label: 'Terms', href: '/terms' },
    ],
  },
  {
    title: 'Resources',
    links: [
      { label: 'GitHub', href: GITHUB_URL, external: true, icon: true },
      { label: 'MCP specification', href: 'https://modelcontextprotocol.io', external: true },
    ],
  },
]

export function SiteFooter() {
  return (
    <footer className="border-t-2 border-foreground">
      <div className="mx-auto flex max-w-6xl flex-col gap-12 px-5 pt-14 pb-10">
        <div className="flex flex-col gap-10 md:flex-row md:justify-between">
          <div className="flex max-w-sm flex-col gap-4">
            <a href="/" className="text-2xl font-extrabold tracking-tighter">
              BuyLo<span className="text-primary">.</span>
            </a>
            <p className="text-sm leading-relaxed text-muted-foreground">
              The coupon MCP server for AI assistants. Promo codes, delivered right where you
              already shop.
            </p>
            <address className="font-mono text-[13px] leading-relaxed text-muted-foreground not-italic">
              {COMPANY.legalName}
              <br />
              {COMPANY.street}
              <br />
              {COMPANY.cityLine}
            </address>
          </div>

          <nav aria-label="Footer" className="grid grid-cols-2 gap-8 sm:grid-cols-3 md:gap-16">
            {COLUMNS.map((column) => (
              <div key={column.title} className="flex flex-col gap-3">
                <p className="font-mono text-[11px] tracking-[0.2em] text-muted-foreground uppercase">
                  {column.title}
                </p>
                <ul className="flex flex-col gap-2.5">
                  {column.links.map((link) => (
                    <li key={link.href}>
                      <a
                        href={link.href}
                        className="inline-flex items-center gap-2 text-sm font-semibold underline-offset-4 hover:underline"
                        {...(link.external ? { target: '_blank', rel: 'noreferrer' } : {})}
                      >
                        {link.icon ? <GitHubIcon /> : null}
                        {link.label}
                      </a>
                    </li>
                  ))}
                </ul>
              </div>
            ))}
          </nav>
        </div>

        <div className="flex flex-col gap-2 border-t border-dashed border-foreground/40 pt-6 font-mono text-[12px] leading-relaxed text-muted-foreground md:flex-row md:justify-between">
          <span>&copy; 2026 {COMPANY.legalName}</span>
          <span className="text-pretty">
            Independent project; not affiliated with listed stores or AI providers. Orders, prices
            and codes shown are examples.
          </span>
        </div>
      </div>
    </footer>
  )
}
