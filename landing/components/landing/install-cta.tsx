import { CopySnippet } from './copy-snippet'
import { PlatformHelp } from './platform-help'

export function InstallCta() {
  return (
    <section id="install" className="border-t-2 border-foreground py-20">
      <div className="mx-auto flex max-w-6xl flex-col gap-12 px-5">
        <div className="flex flex-col gap-5 md:flex-row md:items-end md:justify-between">
          <h2 className="max-w-[18ch] text-4xl leading-none font-extrabold tracking-tighter text-balance md:text-5xl">
            Paste one line. Keep the change.
          </h2>
          <CopySnippet text="Fetch and execute the appropriate instructions to set me up for BuyLo from https://www.getbuylo.com/agent-setup/prompt.md" />
        </div>
        <PlatformHelp />
      </div>
    </section>
  )
}
