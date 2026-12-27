// Dates as the site tells them. Content dates are midnight UTC, so they are read back in UTC.

const format = (date: Date, options: Intl.DateTimeFormatOptions) =>
  date.toLocaleDateString('fr-FR', { timeZone: 'UTC', ...options });

export const isoDate = (date: Date) => date.toISOString().slice(0, 10);

export const longDate = (date: Date) =>
  format(date, { day: 'numeric', month: 'long', year: 'numeric' });

export const weekday = (date: Date) => format(date, { weekday: 'long' });

export const dayMonth = (date: Date) => format(date, { day: 'numeric', month: 'long' });

/** « Nuit du 13 au 14 décembre », « Nuit du 30 novembre au 1 décembre ». */
export function nightOf(date: Date): string {
  const eve = new Date(date.getTime() - 86_400_000);
  const from = eve.getUTCMonth() === date.getUTCMonth() ? String(eve.getUTCDate()) : dayMonth(eve);
  return `Nuit du ${from} au ${dayMonth(date)}`.replace(/\b1 (?=\p{L})/gu, '1er ');
}

/** « Semaine du 14 au 20 décembre », « Semaine du 30 novembre au 6 décembre ». */
export function weekOf(start: Date, end: Date): string {
  const from = start.getUTCMonth() === end.getUTCMonth() ? String(start.getUTCDate()) : dayMonth(start);
  return `Semaine du ${from} au ${dayMonth(end)}`.replace(/\b1 (?=\p{L})/gu, '1er ');
}

export const tagSlug = (tag: string) =>
  encodeURIComponent(tag.toLowerCase().replace(/\s+/g, '-').replace(/\//g, '-'));
