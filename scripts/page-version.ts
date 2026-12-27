import { createHash } from 'node:crypto';
import type { Plugin } from 'vite';

// Marks the page with a version that changes whenever anything on the site changes.
export function pageVersion(): Plugin {
  return {
    name: 'page-version',
    apply: 'build',
    transformIndexHtml: {
      order: 'post',
      handler: (html) => [
        {
          tag: 'meta',
          attrs: {
            name: 'version',
            content: createHash('sha256').update(html).digest('hex').slice(0, 12),
          },
          injectTo: 'head',
        },
      ],
    },
  };
}
