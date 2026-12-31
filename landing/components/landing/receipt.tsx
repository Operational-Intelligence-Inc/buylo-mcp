const LINES = [
  { label: 'Wool Runner x1', value: '$98.00', tone: 'item' },
  { label: 'Tree Dasher x1', value: '$116.00', tone: 'item' },
  { label: 'SUBTOTAL', value: '$214.00', tone: 'dim' },
  { label: 'BUYLO CODE SLEEP20', value: '-$42.80', tone: 'coupon' },
  { label: 'SHIPPING', value: 'FREE', tone: 'dim' },
] as const

const STEP_MS = 220
const START_MS = 300
const TOTAL_DELAY = START_MS + LINES.length * STEP_MS

const toneClass = {
  item: '',
  dim: 'text-muted-foreground',
  coupon: 'font-bold text-primary',
}

export function Receipt() {
  return (
    <div
      role="img"
      aria-label="Example receipt: subtotal $214, BuyLo code SLEEP20 saves $42.80, total $171.20"
      className="receipt-edges relative w-full max-w-sm rotate-[1.5deg] bg-card px-6 pt-7 pb-9 font-mono text-[13px] text-card-foreground shadow-[0_30px_60px_-30px_rgba(17,20,19,0.45)]"
    >
      <div className="flex flex-col items-center">
        <span className="text-lg font-bold tracking-[0.2em]">BUYLO</span>
        <span className="text-[11px] text-muted-foreground">ORDER #48213 · 12/23/2026</span>
      </div>
      <hr className="my-3.5 border-0 border-t-[1.5px] border-dashed border-foreground" />
      <div className="flex flex-col">
        {LINES.map((line, i) => (
          <div
            key={line.label}
            className={`animate-print flex justify-between gap-3 ${toneClass[line.tone]}`}
            style={{ animationDelay: `${START_MS + i * STEP_MS}ms` }}
          >
            <span>{line.label}</span>
            <span>{line.value}</span>
          </div>
        ))}
      </div>
      <hr className="my-3.5 border-0 border-t-[1.5px] border-dashed border-foreground" />
      <div
        className="animate-print flex justify-between text-[15px] font-bold"
        style={{ animationDelay: `${TOTAL_DELAY}ms` }}
      >
        <span>TOTAL</span>
        <span>$171.20</span>
      </div>
      <div
        className="animate-stamp mt-4 flex flex-col items-center bg-secondary p-3 text-secondary-foreground"
        style={{ animationDelay: `${TOTAL_DELAY + 350}ms` }}
      >
        <span>YOU SAVED</span>
        <span className="text-[26px] font-bold text-primary">$42.80</span>
        <span>found by your AI in 1.2s</span>
      </div>
      <div aria-hidden="true" className="barcode mt-4 h-10" />
    </div>
  )
}
