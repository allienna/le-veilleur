import { toString } from 'mdast-util-to-string';

const LAID_OUT_BY_THE_PAGE = ['Aussi dans la veille', 'Sources', 'Pour aller plus loin'];

// A blog post keeps everything but its « Sources », which BlogLayout lays out.
function takeOutBlogSources(tree) {
  const start = tree.children.findIndex(
    (node) => node.type === 'heading' && node.depth === 2 && toString(node).trim() === 'Sources'
  );
  if (start < 0) return;
  const length = tree.children
    .slice(start + 1)
    .findIndex((node) => (node.type === 'heading' && node.depth === 2) || node.type === 'thematicBreak');
  tree.children.splice(start, length < 0 ? Infinity : length + 1);
}

// Keeps the article itself: its title and the sections above are rendered by ArticleLayout (see
// src/lib/article.ts), and the mention of AI that older articles end with is dropped.
export function remarkArticleParts() {
  return function (tree, file) {
    if (file.path?.includes('/content/blog/')) return takeOutBlogSources(tree);
    if (!/\/content\/(articles|digests)\//.test(file.path ?? '')) return;
    const end = tree.children.findIndex(
      (node) => node.type === 'heading' && LAID_OUT_BY_THE_PAGE.includes(toString(node).trim())
    );
    if (end >= 0) tree.children.length = end;
    tree.children = tree.children.filter(
      (node) =>
        !(node.type === 'heading' && node.depth === 1) &&
        !(node.type === 'paragraph' && toString(node).startsWith('Cet article a été rédigé en m'))
    );
    while (tree.children.at(-1)?.type === 'thematicBreak') tree.children.pop();
  };
}
