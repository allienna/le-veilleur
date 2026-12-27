import { getCollection } from 'astro:content';
import { newestFirst, notebookLine } from '../lib/notebook';

// What the notebook page searches: loaded once the page is up, not part of it.
export async function GET() {
  const fiches = (await getCollection('fiches')).sort(newestFirst);
  return new Response(JSON.stringify(fiches.map(notebookLine)), {
    headers: { 'Content-Type': 'application/json; charset=utf-8' },
  });
}
