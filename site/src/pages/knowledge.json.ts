import { getCollection } from 'astro:content';

// The derived index the Minion reads back (minion/src/minion/knowledge/): everything published,
// as one JSON document rebuilt on each deploy. The markdown in git stays the source of truth.
// Its shape is a contract with minion/src/minion/knowledge/models.py.

const DEEP_DIVE = '\n## Analyse approfondie';
const WHY = '\n## Pourquoi ça compte';

const isoDay = (date: Date) => date.toISOString().slice(0, 10);

// A fiche without its « Analyse approfondie »: that section makes up most of the file, and until
// 2026-12-25 it translated the whole source. It may hold headings of its own, hence the last « Pourquoi » heading.
function digest(body: string): string {
  const start = body.indexOf(DEEP_DIVE);
  if (start === -1) return body.trim();
  const end = body.lastIndexOf(WHY);
  return (body.slice(0, start) + (end > start ? body.slice(end) : '')).trim();
}

export async function GET() {
  const [articles, fiches] = await Promise.all([getCollection('articles'), getCollection('fiches')]);

  const index = {
    articles: articles
      .map(({ data, body }) => ({
        date: isoDay(data.date),
        title: data.title,
        themes: data.themes,
        positions: data.positions ?? [],
        body,
      }))
      .sort((a, b) => a.date.localeCompare(b.date)),
    fiches: fiches
      .map(({ slug, data, body }) => ({
        slug,
        date: isoDay(data.date),
        title: data.title,
        url: data.url,
        canonical_url: data.canonical_url ?? null,
        theme: data.theme,
        keywords: data.keywords,
        used_in: data.used_in,
        digest: digest(body),
      }))
      .sort((a, b) => a.slug.localeCompare(b.slug)),
  };

  return new Response(JSON.stringify(index), {
    headers: { 'Content-Type': 'application/json; charset=utf-8' },
  });
}
