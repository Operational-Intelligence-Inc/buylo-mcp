import { ButtonLink } from './button-link'
import { GITHUB_URL, GitHubIcon } from './github-icon'

export function SiteHeader() {
  return (
    <header className="sticky top-3 z-50 mx-auto max-w-6xl px-5 pt-3 before:absolute before:-top-3 before:bottom-0 before:left-1/2 before:-z-10 before:w-screen before:-translate-x-1/2 before:bg-background before:content-[''] md:top-4 md:pt-4 md:before:-top-4">
      {/* Negative margin widens the card past the page column; padding = margin - 2px border keeps contents on the column edges. */}
      <nav
        aria-label="Main"
        className="-mx-3 flex items-center justify-between rounded-lg border-2 border-foreground bg-card/90 px-2.5 py-2.5 shadow-[4px_4px_0_0_var(--foreground)] backdrop-blur-md xl:-mx-16 xl:px-[62px]"
      >
        <a href="/" className="text-2xl font-extrabold tracking-tighter">
          BuyLo<span className="text-primary">.</span>
        </a>
        <div className="flex items-center gap-4 md:gap-6">
          <a href="/blog" className="text-sm font-semibold underline-offset-4 hover:underline">
            Blog
          </a>
          <a
            href={GITHUB_URL}
            target="_blank"
            rel="noreferrer"
            className="inline-flex items-center gap-2 text-sm font-semibold underline-offset-4 hover:underline"
          >
            <GitHubIcon className="size-5" />
            <span className="sr-only sm:not-sr-only">GitHub</span>
            <span className="sr-only">(opens in a new tab)</span>
          </a>
          <ButtonLink href="/#install">Install</ButtonLink>
        </div>
      </nav>
    </header>
  )
}
