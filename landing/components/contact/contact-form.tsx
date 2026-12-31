'use client'

import { useActionState } from 'react'
import { type ContactState, sendContactMessage } from '@/app/contact/actions'

const initialState: ContactState = { status: 'idle', message: '' }

const inputClass =
  'w-full rounded-md border-2 border-foreground bg-card px-4 py-3 text-base text-foreground placeholder:text-muted-foreground focus-visible:outline-3 focus-visible:outline-offset-2 focus-visible:outline-ring'

export function ContactForm() {
  const [state, formAction, pending] = useActionState(sendContactMessage, initialState)

  if (state.status === 'success') {
    return (
      <div role="status" className="flex flex-col gap-3 rounded-md border-2 border-foreground bg-card p-6">
        <p className="font-mono text-xs tracking-[0.2em] text-primary uppercase">Message sent</p>
        <p className="text-lg leading-relaxed">{state.message}</p>
      </div>
    )
  }

  return (
    <form action={formAction} className="flex flex-col gap-5">
      <div aria-hidden="true" className="sr-only">
        <label htmlFor="website">Leave this field empty</label>
        <input id="website" name="website" type="text" tabIndex={-1} autoComplete="off" />
      </div>

      <div className="flex flex-col gap-2">
        <label htmlFor="name" className="text-sm font-bold">
          Name
        </label>
        <input
          id="name"
          name="name"
          type="text"
          required
          maxLength={100}
          autoComplete="name"
          defaultValue={state.fields?.name}
          placeholder="Your name"
          className={inputClass}
        />
      </div>

      <div className="flex flex-col gap-2">
        <label htmlFor="email" className="text-sm font-bold">
          Email
        </label>
        <input
          id="email"
          name="email"
          type="email"
          required
          maxLength={254}
          autoComplete="email"
          defaultValue={state.fields?.email}
          placeholder="you@example.com"
          className={inputClass}
        />
      </div>

      <div className="flex flex-col gap-2">
        <label htmlFor="message" className="text-sm font-bold">
          Message
        </label>
        <textarea
          id="message"
          name="message"
          required
          maxLength={5000}
          rows={6}
          defaultValue={state.fields?.message}
          placeholder="How can we help?"
          className={`${inputClass} resize-y leading-relaxed`}
        />
      </div>

      <p aria-live="polite" className="min-h-5 text-sm font-semibold text-primary">
        {state.status === 'error' ? state.message : ''}
      </p>

      <button
        type="submit"
        disabled={pending}
        className="inline-flex items-center justify-center self-start rounded-md border-2 border-foreground bg-secondary px-6 py-3 text-sm font-bold text-secondary-foreground transition-colors hover:border-primary hover:bg-primary focus-visible:outline-3 focus-visible:outline-offset-3 focus-visible:outline-ring disabled:opacity-60"
      >
        {pending ? 'Sending...' : 'Send message'}
      </button>
    </form>
  )
}
