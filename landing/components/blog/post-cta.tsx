import { ButtonLink } from '@/components/landing/button-link'

export function PostCta() {
  return (
    <aside
      aria-label="Try BuyLo"
      className="flex max-w-2xl flex-col gap-5 rounded-md border-2 border-foreground bg-card p-6 md:flex-row md:items-center md:justify-between md:gap-8"
    >
      <div className="flex flex-col gap-2">
        <p className="font-mono text-xs tracking-[0.14em] text-muted-foreground uppercase">
          MCP server for coupon codes
        </p>
        <p className="text-lg leading-snug font-bold text-pretty">
          Let your AI assistant look up recently seen promo codes for the store you ask about.
        </p>
      </div>
      <div className="flex shrink-0 flex-wrap gap-2.5">
        <ButtonLink href="/#install">Add BuyLo to your AI</ButtonLink>
        <ButtonLink href="/#how" variant="outline">
          How it works
        </ButtonLink>
      </div>
    </aside>
  )
}
