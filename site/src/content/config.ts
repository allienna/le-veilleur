import { defineCollection, z } from 'astro:content';

const articles = defineCollection({
  type: 'content',
  schema: z.object({
    title: z.string(),
    date: z.coerce.date(),
    themes: z.array(z.string()).default([]),
    sources: z.number().optional(),
    positions: z.array(z.string()).optional(),
    image: z.string().optional(),
  }),
});

const blog = defineCollection({
  type: 'content',
  schema: z.object({
    title: z.string(),
    date: z.coerce.date(),
    description: z.string(),
    themes: z.array(z.string()).default([]),
    image: z.string().optional(),
  }),
});

const fiches = defineCollection({
  type: 'content',
  schema: z.object({
    title: z.string(),
    date: z.coerce.date(),
    url: z.string(),
    canonical_url: z.string().optional(),
    authors: z.array(z.string()).optional(),
    keywords: z.array(z.string()).default([]),
    theme: z.string().default('Autre'),
    tone: z.string().optional(),
    used_in: z.array(z.string()).default([]),
  }),
});

const podcasts = defineCollection({
  type: 'content',
  schema: z.object({
    title: z.string(),
    date: z.coerce.date(),
    audioUrl: z.string().url(),
    durationSeconds: z.number().optional(),
  }),
});

// One digest per ISO week, filed as `2026-w51.md`. Kept out of `articles`, whose slugs are dates.
const digests = defineCollection({
  type: 'content',
  schema: z.object({
    title: z.string(),
    date: z.coerce.date(),
    start: z.coerce.date(),
    end: z.coerce.date(),
    themes: z.array(z.string()).default([]),
    sources: z.number().optional(),
    positions: z.array(z.string()).optional(),
    image: z.string().optional(),
  }),
});

export const collections = { articles, blog, digests, fiches, podcasts };
