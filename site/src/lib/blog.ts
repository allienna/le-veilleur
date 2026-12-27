import { getCollection } from 'astro:content';

/**
 * The blog posts whose day has come. A post dated ahead can be merged early: the first build of its
 * day, usually the one the pipeline's morning commit triggers, puts it online. `npm run dev` shows
 * every post, for proofreading.
 */
export const publishedPosts = () =>
  getCollection('blog', ({ data }) => import.meta.env.DEV || data.date.getTime() <= Date.now());
