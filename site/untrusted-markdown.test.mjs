import assert from 'node:assert/strict';
import { test } from 'node:test';
import { createMarkdownProcessor } from '@astrojs/markdown-remark';
import { remarkUntrusted, renderUntrusted } from './untrusted-markdown.mjs';

const TRAPS = [
  '<script>alert(1)</script>',
  'Du texte <img src=x onerror="alert(1)"> ici',
  '- <iframe src="https://e.io"></iframe>',
  '> <svg onload="alert(1)">',
  '<sub onclick="alert(1)">x</sub>',
  '[clic](javascript:alert(1))',
  '[clic](JaVaScRiPt:alert(1))',
  '[clic](&#106;avascript:alert(1))',
  '[clic][ref]\n\n[ref]: javascript:alert(1)',
  '![image](javascript:alert(1))',
  '[![image](javascript:alert(1))](https://a.io)',
];
const DANGER = /<(?:script|img|iframe|svg|sub )|(?:href|src)="(?!https:)/i;

const processor = await createMarkdownProcessor({ remarkPlugins: [remarkUntrusted] });
const astro = async (text, dir = 'articles') =>
  (await processor.render(text, { fileURL: new URL(`file:///site/src/content/${dir}/x.md`) })).code;

for (const [name, render] of [['marked', renderUntrusted], ['astro', astro]]) {
  test(`${name}: nothing a trapped page writes reaches the reader as HTML`, async () => {
    for (const trap of TRAPS) assert.doesNotMatch(await render(trap), DANGER, trap);
  });

  test(`${name}: ordinary markdown is untouched`, async () => {
    const html = await render('H<sub>2</sub>O, [lien](https://a.io), **gras**, `<b>`, <QueueName>');
    for (const kept of ['<sub>2</sub>', 'href="https://a.io"', '<strong>gras</strong>', '<code>', 'QueueName'])
      assert.ok(html.includes(kept), `${kept} in ${html}`);
  });
}

test('a blog post is written by the author and keeps its HTML', async () => {
  assert.match(await astro('<b>gras</b>', 'blog'), /<b>gras<\/b>/);
});
