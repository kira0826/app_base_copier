import { INode } from 'app/shared/util/menu-utils';
import { translate } from 'app/shared/i18n';

export const getLoginUrl = () => {
  // If you have configured multiple OIDC providers, then, you can update this URL to /login.
  // It will show a Spring Security generated login page with links to configured OIDC providers.
  return `/sign-in`;
};

export const REDIRECT_URL = 'redirectURL';

const DEFAULT_PATHNAME = '/';
const TITLE_SEPARATOR = ' | ';

/** Drops the query string and the hash, collapses repeated slashes and removes the trailing slash. */
const normalizePath = (path: string): string => {
  const clean = path.split(/[?#]/)[0].replaceAll(/\/+/g, DEFAULT_PATHNAME);
  return clean.length > 1 ? clean.replace(/\/$/, '') : clean;
};

/**
 * The node whose path is the given one or, failing that, the one with the longest path that the given one is a child of
 * (`/catalogs/12/edit` belongs to `/catalogs`, but `/catalogs-old` does not). Nodes marked as `exact` only match their own path,
 * and the root `/` never matches a child route.
 */
const findNodeForPath = <T extends INode>(path: string, nodes: T[]): T | undefined => {
  if (path === DEFAULT_PATHNAME) return nodes.find(n => n.to === DEFAULT_PATHNAME);

  const routable = nodes.filter(n => n.to && n.to !== DEFAULT_PATHNAME).map(node => ({ node, to: normalizePath(node.to as string) }));

  const exact = routable.find(({ to }) => to === path);
  if (exact) return exact.node;

  return routable
    .filter(({ node, to }) => !node.exact && path.startsWith(to + DEFAULT_PATHNAME))
    .sort((a, b) => b.to.length - a.to.length)[0]?.node;
};

/**
 * Resolves a node from the given pathname and nodes array, and optionally updates the document title based on the resolved node.
 * Child routes (`/x/:id`, `/x/:id/edit`) resolve to the node of `/x`; the query string and the hash are ignored.
 *
 * @param pathname The current pathname to resolve the node from
 * @param nodes The array of nodes to search through
 * @param titleUpdateStrategy The strategy to update the document title. It can be 'none' (no update), 'default' (reset to base title), or 'full' (include parent and node titles)
 * @returns The resolved node that matches the pathname
 */
export const resolveNodeFromPathname = <T extends INode>(
  pathname: string,
  nodes: T[],
  titleUpdateStrategy: 'none' | 'default' | 'full' = 'none',
): T | undefined => {
  const node = findNodeForPath(normalizePath(pathname), nodes);

  if (node && titleUpdateStrategy !== 'none') {
    const titleParts = document.title.split(TITLE_SEPARATOR);
    const baseTitle = titleParts.at(-1) || document.title;
    if (titleUpdateStrategy === 'default') document.title = baseTitle;
    else {
      const parent = nodes.find(n => n.id === node.parent);
      const parentTitle = parent?.translateKey ? translate(parent.translateKey) : parent?.name;
      const nodeTitle = node.translateKey ? translate(node.translateKey) : node.name;
      document.title = [parentTitle, nodeTitle, baseTitle].filter(Boolean).join(TITLE_SEPARATOR);
    }
  }

  return node;
};
