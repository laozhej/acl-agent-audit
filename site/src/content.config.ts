import { defineCollection } from 'astro:content';
import { z } from 'astro/zod';
import { docsLoader } from '@astrojs/starlight/loaders';
import { docsSchema } from '@astrojs/starlight/schema';

// Scenario pages carry a small record used by the page header and the facts rail.
const scenario = z
  .object({
    id: z.string(),
    category: z.string(),
    categoryHref: z.string(),
    severity: z.string(),
    status: z.string(),
    refs: z.array(z.object({ label: z.string(), anchor: z.string() })),
    checked: z.string().nullable(),
    source: z.string().url(),
    edit: z.string().url(),
    version: z.number(),
  })
  .optional();

export const collections = {
  docs: defineCollection({
    loader: docsLoader(),
    schema: docsSchema({ extend: z.object({ scenario }) }),
  }),
};
