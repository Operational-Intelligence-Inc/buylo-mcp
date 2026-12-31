'use server'

import { Resend } from 'resend'
import { COMPANY } from '@/lib/company'

export type ContactFields = { name: string; email: string; message: string }

export type ContactState = {
  status: 'idle' | 'success' | 'error'
  message: string
  fields?: ContactFields
}

const LIMITS = { name: 100, email: 254, message: 5000 }
const EMAIL_PATTERN = /^[^\s@]+@[^\s@]+\.[^\s@]+$/

const DEFAULT_RECIPIENTS = [COMPANY.email, 'justin@getbuylo.com', 'julia@getbuylo.com']

function contactRecipients() {
  const configured = process.env.CONTACT_TO_EMAIL?.split(',')
    .map((address) => address.trim())
    .filter(Boolean)
  return configured?.length ? configured : DEFAULT_RECIPIENTS
}

function field(formData: FormData, key: string) {
  const value = formData.get(key)
  return typeof value === 'string' ? value.trim() : ''
}

export async function sendContactMessage(
  _previous: ContactState,
  formData: FormData,
): Promise<ContactState> {
  const success: ContactState = {
    status: 'success',
    message: 'Thanks. Your message is on its way and we will get back to you soon.',
  }

  // Honeypot: real visitors never see or fill this field.
  if (field(formData, 'website')) return success

  const name = field(formData, 'name').replace(/[\r\n\t]+/g, ' ')
  const email = field(formData, 'email')
  const message = field(formData, 'message')
  const fail = (text: string): ContactState => ({
    status: 'error',
    message: text,
    fields: {
      name: name.slice(0, LIMITS.name),
      email: email.slice(0, LIMITS.email),
      message: message.slice(0, LIMITS.message),
    },
  })

  if (!name || name.length > LIMITS.name) {
    return fail(`Please enter your name (up to ${LIMITS.name} characters).`)
  }
  if (email.length > LIMITS.email || !EMAIL_PATTERN.test(email)) {
    return fail('Please enter a valid email address.')
  }
  if (!message || message.length > LIMITS.message) {
    return fail(`Please enter a message (up to ${LIMITS.message.toLocaleString()} characters).`)
  }

  const apiKey = process.env.RESEND_API_KEY
  if (!apiKey) {
    return fail(`Our contact form is not set up yet. Please email us at ${COMPANY.email}.`)
  }

  const resend = new Resend(apiKey)
  const { error } = await resend.emails.send({
    from: process.env.CONTACT_FROM_EMAIL ?? 'BuyLo <contact@getbuylo.com>',
    to: contactRecipients(),
    replyTo: email,
    subject: `BuyLo contact: ${name}`,
    text: `Name: ${name}\nEmail: ${email}\n\n${message}`,
  })

  if (error) {
    console.error('Contact form send failed:', error.name, error.message)
    return fail(`We could not send your message. Please try again or email us at ${COMPANY.email}.`)
  }

  return success
}
