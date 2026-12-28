import { Marked } from 'marked';

// Articles, digests and notes are written by a model that reads pages written by strangers, and are
// published without anyone rereading them. Markdown lets HTML through: here it is shown as the text
// it is, so that a trapped page cannot get a script onto the site. Blog posts are the author's own.

/** Without attributes, these can do nothing. The notes use them for formulas. */
const HARMLESS_TAG = /^<\/?su[bp]>$/i;

/** A list of what is allowed: `javascript:` has too many spellings to be looked for. */
export const isSafeUrl = (url) => /^(?:https?:\/\/|mailto:|\/|#)/i.test(url);

const escape = (text) =>
  text.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');

const marked = new Marked({
  renderer: {
    html({ text, block }) {
      if (HARMLESS_TAG.test(text.trim())) return text;
      return block ? `<p>${escape(text.trim())}</p>\n` : escape(text);
    },
    // `false` hands over to marked's own renderer.
    link({ href, tokens }) {
      return isSafeUrl(href) ? false : this.parser.parseInline(tokens);
    },
    image({ href, text }) {
      return isSafeUrl(href) ? false : escape(text);
    },
  },
});

/** For the parts of an article, and the notes, that the layouts render themselves. */
export const renderUntrusted = (markdown) => marked.parse(markdown);

const HOLDS_BLOCKS = ['root', 'blockquote', 'listItem', 'footnoteDefinition'];

function neutralise(node) {
  node.children = node.children.flatMap((child) => {
    if (child.children) neutralise(child);
    if (child.type === 'html' && !HARMLESS_TAG.test(child.value.trim())) {
      const text = { type: 'text', value: child.value };
      return HOLDS_BLOCKS.includes(node.type) ? { type: 'paragraph', children: [text] } : text;
    }
    if (['link', 'image', 'definition'].includes(child.type) && !isSafeUrl(child.url)) {
      return child.type === 'image' ? { type: 'text', value: child.alt ?? '' } : (child.children ?? []);
    }
    return child;
  });
}

/** The same for what Astro renders. */
export function remarkUntrusted() {
  return function (tree, file) {
    if (!file.path?.includes('/content/blog/')) neutralise(tree);
  };
}
