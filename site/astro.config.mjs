import { defineConfig } from 'astro/config';
import mdx from '@astrojs/mdx';
import tailwind from '@astrojs/tailwind';
import { remarkArticleParts } from './remark-article-parts.mjs';
import { remarkReadingTime } from './remark-reading-time.mjs';
import { remarkUntrusted } from './untrusted-markdown.mjs';

export default defineConfig({
  site: 'https://allienne.fr',
  base: '/le-veilleur',
  integrations: [mdx(), tailwind()],
  output: 'static',
  markdown: {
    remarkPlugins: [remarkReadingTime, remarkArticleParts, remarkUntrusted],
  },
});
