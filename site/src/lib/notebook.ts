import type { CollectionEntry } from 'astro:content';
import { siteOf, originalUrl, typeset } from './article';
import { isoDate, longDate } from './night';

// One line of the owl's notebook. Rendered by FicheList at build time, and by the notebook page's
// script from `fiches.json`: both read this shape.
export interface NotebookLine {
  slug: string;
  title: string;
  /** « Joe Reis · joereis.substack.com · 14 décembre 2026 ». */
  origin: string;
  theme: string;
  summary: string;
  keywords: string[];
  nights: string[];
}

const SUMMARY_LENGTH = 240;

function summaryOf(body: string): string {
  const text = body.match(/^## Résumé\n+([\s\S]*?)(?=^## |(?![\s\S]))/m)?.[1] ?? '';
  const plain = text.replace(/[*`]/g, '').replace(/\s+/g, ' ').trim();
  if (plain.length <= SUMMARY_LENGTH) return plain;
  return `${plain.slice(0, plain.lastIndexOf(' ', SUMMARY_LENGTH))}…`;
}

export const ficheUrl = ({ data }: CollectionEntry<'fiches'>) =>
  data.canonical_url ?? originalUrl(data.url);

export const ficheSite = (fiche: CollectionEntry<'fiches'>) => siteOf(ficheUrl(fiche));

export function notebookLine(fiche: CollectionEntry<'fiches'>): NotebookLine {
  const { title, authors, theme, keywords, used_in, date } = fiche.data;
  return {
    slug: fiche.slug,
    title,
    origin: [authors?.join(', '), ficheSite(fiche), longDate(date)].filter(Boolean).join(' · '),
    theme,
    summary: typeset(summaryOf(fiche.body)),
    keywords,
    nights: used_in.length > 0 ? used_in : [isoDate(date)],
  };
}

export const newestFirst = (a: CollectionEntry<'fiches'>, b: CollectionEntry<'fiches'>) =>
  b.data.date.getTime() - a.data.date.getTime() || a.slug.localeCompare(b.slug);
