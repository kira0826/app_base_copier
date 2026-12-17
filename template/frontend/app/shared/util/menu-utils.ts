import { SvgIconProps } from '@mui/material/SvgIcon';
import { translate } from 'app/shared/i18n';

export interface INode {
  id: number | string;
  name?: string;
  translateKey?: string;
  color?: string;
  Icon?: (props: SvgIconProps) => React.JSX.Element;
  EndIcon?: (props: SvgIconProps) => React.JSX.Element;
  to?: string;
  onClick?: () => void;
  items?: INode[];
  parent?: number | string;
  secondaryText?: string;
  isSelected?: boolean;
  height?: string;
  defaultBgColor?: string;
  defaultHoverBgColor?: string;
  selectedBgColor?: string;
  selectedHoverBgColor?: string;
  defaultColor?: string;
  selectedColor?: string;
  primaryFontSize?: string;
  dataCy?: string;
  open?: boolean;
  /** Only select this node on its own path, not on the child routes below it (`/chat` but not `/chat/12`). */
  exact?: boolean;
}

export const buildNodeTree = ({ nodes, allowSingleItemFolders = true }: { nodes: INode[]; allowSingleItemFolders?: boolean }): INode[] => {
  const filteredNodes = nodes
    .map((node: INode) => {
      if (node.to) return node;
      if (nodes.some(item => item.parent === node.id)) return { ...node, items: [] };
      return null;
    })
    .filter((node): node is INode => node !== null);

  const map = new Map<number | string, INode>(filteredNodes.map(node => [node.id, node]));
  const tree: INode[] = [];

  filteredNodes.forEach((node: INode) => {
    if (node.parent) {
      const parentNode = map.get(node.parent);
      if (parentNode?.items) parentNode.items.push(node);
    } else {
      const selfNode = map.get(node.id);
      if (selfNode) tree.push(selfNode);
    }
  });

  if (!allowSingleItemFolders)
    map.forEach((node: INode) => {
      if (node.items?.length === 1) {
        node.id = node.items[0].id;
        node.to = node.items[0].to;
        node.secondaryText = node.items[0].name ? node.items[0].name : translate(node.items[0].translateKey || '');
        node.EndIcon = node.items[0].EndIcon;
        node.items = undefined;
      }
    });

  return tree;
};

export const markSelection = (nodes: INode[], targetIds: (number | string)[]): void => {
  nodes.forEach(node => {
    if (targetIds.includes(node.id)) node.isSelected = true;
    else node.isSelected = false;
  });
};

/**
 * Every ancestor of a node, from its closest parent up to the root, found by following its `parent` chain through the given nodes.
 * The chain stops at a parent that is not in the list, and a cycle of parents is only followed once.
 */
export const getAncestors = (nodes: INode[], node?: INode): INode[] => {
  const byId = new Map(nodes.map(item => [item.id, item]));
  const ancestors: INode[] = [];
  const visited = new Set<number | string>();
  let parentId = node?.parent;
  while (parentId !== undefined && !visited.has(parentId)) {
    visited.add(parentId);
    const parent = byId.get(parentId);
    if (!parent) break;
    ancestors.push(parent);
    parentId = parent.parent;
  }
  return ancestors;
};

/**
 * Marks as open every folder that contains the selected node, however deep it is nested.
 */
export const openAncestors = (nodes: INode[], selected?: INode): void => {
  getAncestors(nodes, selected).forEach(ancestor => {
    ancestor.open = true;
  });
};
