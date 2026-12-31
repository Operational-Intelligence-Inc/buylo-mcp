import { Check, X } from 'lucide-react'

const THEM = [
  'Spies on your browsing activity',
  'Only works in browsers',
  'Hides the best code from you',
  'Steals commission from your fav content creator',
  'Closed source, so you take their word for it',
]
const US = [
  'Only sees the store you ask about',
  'Works wherever your AI works',
  'Shows every code, best first',
  'Never touches your content creator’s commission',
  'Open source, so you can check for yourself',
]

export function Comparison() {
  return (
    <section id="compare" className="border-t-2 border-foreground py-20">
      <div className="mx-auto max-w-6xl px-5">
        <h2 className="max-w-[18ch] text-4xl leading-none font-extrabold tracking-tighter text-balance md:text-5xl">
          Coupon extensions vs. BuyLo
        </h2>
        <div className="mt-9 grid grid-cols-1 gap-3.5 md:grid-cols-2">
          <div className="flex flex-col gap-2.5 border-2 border-dashed border-foreground p-6">
            <h3 className="text-sm font-bold tracking-[0.12em] text-muted-foreground uppercase">Browser extensions</h3>
            <ul className="flex flex-col gap-2.5">
              {THEM.map((t) => (
                <li key={t} className="flex items-start gap-2.5">
                  <X aria-hidden="true" className="mt-0.5 size-5 shrink-0 text-primary" strokeWidth={3} />
                  <span>{t}</span>
                </li>
              ))}
            </ul>
          </div>
          <div className="flex flex-col gap-2.5 border-2 border-foreground bg-card p-6 text-card-foreground">
            <h3 className="text-sm font-bold tracking-[0.12em] uppercase">BuyLo</h3>
            <ul className="flex flex-col gap-2.5">
              {US.map((t) => (
                <li key={t} className="flex items-start gap-2.5">
                  <Check aria-hidden="true" className="mt-0.5 size-5 shrink-0" strokeWidth={3} />
                  <span>{t}</span>
                </li>
              ))}
            </ul>
          </div>
        </div>
      </div>
    </section>
  )
}
