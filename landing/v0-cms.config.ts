import { z } from 'zod'
import { defaultSchema, defineCollection, defineConfig, fields } from 'v0-cms/config'

export default defineConfig({
  collections: {
    blog: defineCollection({
      label: 'Blog',
      schema: defaultSchema.extend({
        author: fields.reference('authors').optional(),
        seoTitle: z
          .string()
          .max(60)
          .optional()
          .describe('Shorter title for search results. " | BuyLo" is added automatically.'),
      }),
    }),
    authors: defineCollection({
      label: 'Authors',
      body: false,
      titleField: 'name',
      schema: z.object({
        name: z.string().min(1),
        role: z.string().optional(),
        bio: fields.textarea().optional(),
        avatar: fields.image().optional(),
        url: fields.url().optional(),
        sameAs: z.array(fields.url()).optional(),
      }),
    }),
  },
})
