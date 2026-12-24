import type { CollectionEntry } from 'astro:content';

// The parts of an article's markdown that the page lays out itself. `remark-article-parts.mjs`
// takes the same parts out of the rendered body: the section names are a contract between the two
// and the `/generate` spec.

export interface Source {
  title: string;
  /** Where the reader is sent: the original page whenever it can be known. */
  url: string;
  /** Undefined when only a newsletter's redirect is known. */
  site?: string;
  authors: string[];
  /** Slug of our own notes on it. */
  fiche?: string;
}

export interface ArticleParts {
  sources: Source[];
  alsoSeen: (Source & { analysis: string })[];
  further: (Source & { description: string })[];
}

const REDIRECTS =
  /(^|\.)(tracking\.tldrnewsletter\.com|links\.tldrnewsletter\.com|leadershipintech\.com|programmingdigest\.net|link\.mail\.beehiiv\.com|dataelixir\.com|substack\.com\/redirect)/;

/** TLDR's tracking links carry the real address: send the reader straight there. */
export function originalUrl(url: string): string {
  const wrapped = url.match(/^https:\/\/(?:tracking|links)\.tldrnewsletter\.com\/CL0\/([^/]+)/);
  if (!wrapped) return url;
  try {
    const target = new URL(decodeURIComponent(wrapped[1]));
    for (const key of [...target.searchParams.keys()]) {
      if (key.startsWith('utm_')) target.searchParams.delete(key);
    }
    return target.href;
  } catch {
    return url;
  }
}

export function siteOf(url: string): string | undefined {
  try {
    const { hostname, pathname } = new URL(url);
    if (REDIRECTS.test(hostname + pathname)) return undefined;
    const publication = hostname === 'open.substack.com' && pathname.match(/^\/pub\/([^/]+)/);
    return publication ? `${publication[1]}.substack.com` : hostname.replace(/^www\./, '');
  } catch {
    return undefined;
  }
}

const section = (body: string, name: string) =>
  body.match(new RegExp(`^## ${name}\\n([\\s\\S]*?)(?=^## |^---$|(?![\\s\\S]))`, 'm'))?.[1] ?? '';

export function articleParts(body: string, fiches: CollectionEntry<'fiches'>[]): ArticleParts {
  const byUrl = new Map(fiches.map((fiche) => [fiche.data.url, fiche]));

  const source = (title: string, link: string): Source => {
    const fiche = byUrl.get(link);
    const url = fiche?.data.canonical_url ?? originalUrl(link);
    return { title, url, site: siteOf(url), authors: fiche?.data.authors ?? [], fiche: fiche?.slug };
  };

  return {
    sources: [...section(body, 'Sources').matchAll(/^\s*\d+\.\s*\[(.+)\]\((\S+?)\)/gm)].map((m) =>
      source(m[1], m[2])
    ),
    alsoSeen: [
      ...section(body, 'Aussi dans la veille').matchAll(
        /^### \[(.+)\]\((\S+?)\)\s*\n([\s\S]*?)(?=^### |(?![\s\S]))/gm
      ),
    ].map((m) => ({ ...source(m[1], m[2]), analysis: m[3].trim() })),
    further: [
      ...section(body, 'Pour aller plus loin').matchAll(/^\s*-\s*\[(.+)\]\((\S+?)\)(?:\s*—\s*(.+))?/gm),
    ].map((m) => ({ ...source(m[1], m[2]), description: capitalize(m[3]?.trim() ?? '') })),
  };
}

export const byline = ({ authors, site }: Source) =>
  [authors.join(', '), site].filter(Boolean).join(' · ');

/** French typography for text or HTML, code left alone: curly apostrophes, no orphaned « : » or « ? ». */
export const typeset = (html: string) =>
  html
    .split(/(<pre[\s\S]*?<\/pre>|<code[\s\S]*?<\/code>|<[^>]+>)/)
    .map((part) =>
      part.startsWith('<')
        ? part
        : part
            .replace(/(\p{L})(?:'|&#39;|&#x27;)(?=[\p{L}«<]|$)/gu, '$1’')
            .replace(/ (?=[:;?!»%])/g, '\u00a0')
            .replace(/« /g, '«\u00a0')
    )
    .join('');

const capitalize = (text: string) => text.charAt(0).toUpperCase() + text.slice(1);

const escape = (text: string) =>
  text.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');

/**
 * « [1] » in the rendered text becomes a note: in the margin on a wide screen, unfolded on demand
 * elsewhere. A source cited again keeps its number, and unfolds on demand everywhere.
 */
export function withNotes(html: string, sources: Source[]): string {
  const cited = new Set<string>();
  let notes = 0;
  return html.replace(/\s*\[<a href="[^"]*"[^>]*>(\d+)<\/a>\]/g, (original, number: string) => {
    const source = sources[Number(number) - 1];
    if (!source) return original;
    const id = `note-${++notes}`;
    const again = cited.has(number) ? ' again' : '';
    cited.add(number);
    const by = byline(source);
    return (
      `<button type="button" class="cite${again}" aria-expanded="false" aria-controls="${id}" aria-label="Source ${number}">${number}</button>` +
      `<span class="note${again}" id="${id}">` +
      `<a href="${escape(source.url)}" target="_blank" rel="noopener noreferrer">${escape(source.title)}</a>` +
      (by ? `<span>${escape(by)}</span>` : '') +
      '</span>'
    );
  });
}
