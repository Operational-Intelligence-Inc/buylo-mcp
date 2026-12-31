import { ButtonLink } from './button-link'
import { GITHUB_URL } from './github-icon'
import { Receipt } from './receipt'

export function Hero() {
  return (
    <div className="mx-auto flex max-w-6xl flex-col gap-12 px-5 pt-8 pb-20 md:flex-row md:items-center">
      <div className="flex flex-col gap-6 md:flex-[1.2]">
        <p className="font-mono text-xs tracking-[0.14em] text-muted-foreground uppercase">
          MCP server for coupon codes
        </p>
        <h1 className="text-5xl leading-[0.95] font-extrabold tracking-tighter text-balance sm:text-7xl lg:text-[88px]">
          Your AI already shops. <mark className="highlight bg-transparent text-inherit">Now it saves.</mark>
        </h1>
        <p className="max-w-[46ch] text-lg text-pretty text-muted-foreground">
          BuyLo plugs into Claude, ChatGPT and Cursor. When you shop with your assistant, it looks up recently seen
          promo codes for the store you ask about.
        </p>
        <div className="flex flex-wrap gap-2.5">
          <ButtonLink href="#install">Add BuyLo to your AI</ButtonLink>
          <ButtonLink href="#how" variant="outline">
            See how it works
          </ButtonLink>
        </div>
        <p className="font-mono text-[13px] text-muted-foreground">
          Works with Claude · ChatGPT · Cursor · any MCP client
          <br />
          <a
            href={GITHUB_URL}
            target="_blank"
            rel="noreferrer"
            className="underline underline-offset-4 hover:text-foreground"
          >
            Open source · MIT licensed
            <span className="sr-only"> (opens in a new tab)</span>
          </a>
        </p>
      </div>
      <div className="flex justify-center md:flex-1">
        <Receipt />
      </div>
    </div>
  )
}
