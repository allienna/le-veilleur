import rss from '@astrojs/rss';
import type { APIContext } from 'astro';
import { getCollection } from 'astro:content';
import { publishedPosts } from '../lib/blog';

export async function GET(context: APIContext) {
  const [articles, blogPosts, digests] = await Promise.all([
    getCollection('articles'),
    publishedPosts(),
    getCollection('digests'),
  ]);

  // context.site is the origin only; the site lives under `base` (/le-veilleur).
  const root = new URL(`${import.meta.env.BASE_URL.replace(/\/$/, '')}/`, context.site);

  const items = [
    ...articles.map((article) => ({
      title: article.data.title,
      pubDate: article.data.date,
      link: new URL(`articles/${article.slug}/`, root).toString(),
    })),
    ...digests.map((digest) => ({
      title: `La semaine : ${digest.data.title}`,
      pubDate: digest.data.date,
      link: new URL(`digests/${digest.slug}/`, root).toString(),
    })),
    ...blogPosts.map((post) => ({
      title: post.data.title,
      pubDate: post.data.date,
      ...(post.data.description ? { description: post.data.description } : {}),
      link: new URL(`blog/${post.slug}/`, root).toString(),
    })),
  ].sort((a, b) => b.pubDate.valueOf() - a.pubDate.valueOf());

  return rss({
    title: 'Le Veilleur',
    description: 'Veille technologique quotidienne et articles — Aurélien Allienne.',
    site: root,
    items,
  });
}
