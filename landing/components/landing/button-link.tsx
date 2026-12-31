import type { ReactNode } from 'react'

type ButtonLinkProps = {
  href: string
  children: ReactNode
  variant?: 'solid' | 'outline'
}

export function ButtonLink({ href, children, variant = 'solid' }: ButtonLinkProps) {
  const tone =
    variant === 'solid'
      ? 'border-primary bg-primary text-primary-foreground hover:border-foreground hover:bg-foreground hover:text-background'
      : 'border-foreground bg-transparent text-foreground hover:bg-card'

  return (
    <a
      href={href}
      className={`inline-flex items-center justify-center rounded-md border-2 px-5 py-3 text-sm font-bold transition-colors focus-visible:outline-3 focus-visible:outline-offset-3 focus-visible:outline-ring ${tone}`}
    >
      {children}
    </a>
  )
}
