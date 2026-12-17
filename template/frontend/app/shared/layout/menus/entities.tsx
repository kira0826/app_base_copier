import MenuItem from 'app/shared/layout/menus/menu-item';
import { buildNodeTree, getAncestors, INode, markSelection, openAncestors } from 'app/shared/util/menu-utils';
import { AuthorityType } from 'app/config/constants';
import { useLocation } from 'react-router';
import { useAppSelector } from 'app/config/store';
import { hasAnyAuthority } from 'app/shared/auth/private-route';
import { resolveNodeFromPathname } from 'app/shared/util/url-utils';

export type IEntity = INode & {
  Component?: () => React.JSX.Element;
  authorities: AuthorityType[];
};

export const entityItems: IEntity[] = [];

const flattenNodes = (nodes: INode[]): INode[] =>
  nodes.flatMap(node => (node.items?.length ? [node, ...flattenNodes(node.items)] : [node]));

export const EntitiesMenu = () => {
  const location = useLocation();

  const authorities = useAppSelector<string[]>(state => state.authentication.account.authorities);

  if (entityItems.length === 0) {
    return null;
  }

  const filtered = entityItems.filter(entity => hasAnyAuthority(authorities, entity.authorities));
  const tree = buildNodeTree({ nodes: filtered });
  const flatNodes = flattenNodes(tree);

  const selectedNode = resolveNodeFromPathname(location.pathname, flatNodes, 'full');

  const ancestors = getAncestors(flatNodes, selectedNode);
  markSelection(
    flatNodes,
    [selectedNode?.id, ...ancestors.map(ancestor => ancestor.id)].filter((id): id is string | number => id !== undefined),
  );
  openAncestors(flatNodes, selectedNode);

  return (
    <>
      {tree.map(node => (
        <MenuItem key={node.id} node={node} menuColors />
      ))}
    </>
  );
};
