import { GITHUB_URL } from './github-icon'

const ITEMS = [
  {
    title: 'Ask naturally',
    body: 'Say "find me a code for this" in any chat. Your assistant calls BuyLo for you. No extension, no pop-ups.',
  },
  {
    title: 'Dates, not promises',
    body: 'Every code comes with the date it was last seen. Older codes are flagged as stale, and no code is guaranteed to work.',
  },
  {
    title: 'Your browsing stays yours',
    body: 'BuyLo only sees the store you ask about. It never reads your tabs, cart or history.',
  },
  {
    title: 'Built for agents',
    body: 'Two small tools: find_coupons for lookup, and report_result for aggregate worked/failed feedback after you try a code.',
  },
  {
    title: 'Open source, nothing hidden',
    body: (
      <>
        The BuyLo MCP server is public and MIT licensed. Read exactly what the tools do, see how codes are ranked,
        or host it yourself.{' '}
        <a
          href={GITHUB_URL}
          target="_blank"
          rel="noreferrer"
          className="font-semibold text-foreground underline underline-offset-4 hover:text-primary"
        >
          View the code on GitHub
          <span className="sr-only"> (opens in a new tab)</span>
        </a>
      </>
    ),
  },
]

export function FinePrint() {
  return (
    <section id="how" className="border-t-2 border-foreground py-20">
      <div className="mx-auto max-w-6xl px-5">
        <h2 className="max-w-[18ch] text-4xl leading-none font-extrabold tracking-tighter text-balance md:text-5xl">
          The fine print, in plain English.
        </h2>
        <dl className="mt-9 flex flex-col">
          {ITEMS.map((item) => (
            <div
              key={item.title}
              className="flex flex-col gap-1.5 border-b-[1.5px] border-dashed border-foreground py-5 md:flex-row md:justify-between md:gap-10"
            >
              <dt className="text-xl font-bold tracking-tight md:basis-2/5">{item.title}</dt>
              <dd className="max-w-[60ch] text-muted-foreground md:flex-1 leading-relaxed">{item.body}</dd>
            </div>
          ))}
        </dl>
      </div>
    </section>
  )
}
