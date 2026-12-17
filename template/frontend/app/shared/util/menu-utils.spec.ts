import { getAncestors, INode, markSelection, openAncestors } from './menu-utils';

describe('Menu utils', () => {
  describe('getAncestors', () => {
    const nodes: INode[] = [
      { id: 'root', items: [] },
      { id: 'folder', parent: 'root', items: [] },
      { id: 'leaf', parent: 'folder', to: '/leaf' },
      { id: 'top-level-leaf', to: '/top' },
    ];

    it('should return every ancestor, from the closest one up to the root', () => {
      expect(getAncestors(nodes, nodes[2]).map(node => node.id)).toEqual(['folder', 'root']);
    });

    it('should return nothing for a node without parent or when there is no node', () => {
      expect(getAncestors(nodes, nodes[3])).toEqual([]);
      expect(getAncestors(nodes, undefined)).toEqual([]);
    });

    it('should stop at a parent that is not in the list', () => {
      const orphan: INode[] = [{ id: 'leaf', parent: 'missing', to: '/leaf' }];

      expect(getAncestors(orphan, orphan[0])).toEqual([]);
    });

    it('should not loop forever when the parents form a cycle', () => {
      const cycle: INode[] = [
        { id: 'a', parent: 'b', items: [] },
        { id: 'b', parent: 'a', items: [] },
        { id: 'leaf', parent: 'a', to: '/leaf' },
      ];

      expect(getAncestors(cycle, cycle[2]).map(node => node.id)).toEqual(['a', 'b']);
    });
  });

  describe('markSelection', () => {
    it('should select exactly the given ids and clear the rest', () => {
      const nodes: INode[] = [{ id: 'a', isSelected: true }, { id: 'b' }, { id: 'c' }];

      markSelection(nodes, ['b', 'c']);

      expect(nodes.map(node => node.isSelected)).toEqual([false, true, true]);
    });

    it('should highlight the selected node together with all of its ancestors when they are passed with it', () => {
      const nodes: INode[] = [
        { id: 'root', items: [] },
        { id: 'folder', parent: 'root', items: [] },
        { id: 'leaf', parent: 'folder', to: '/leaf' },
        { id: 'other', to: '/other' },
      ];

      markSelection(nodes, [nodes[2].id, ...getAncestors(nodes, nodes[2]).map(node => node.id)]);

      expect(nodes.filter(node => node.isSelected).map(node => node.id)).toEqual(['root', 'folder', 'leaf']);
    });
  });

  describe('openAncestors', () => {
    const buildNodes = (): INode[] => [
      { id: 'root', items: [] },
      { id: 'folder', parent: 'root', items: [] },
      { id: 'subfolder', parent: 'folder', items: [] },
      { id: 'leaf', parent: 'subfolder', to: '/leaf' },
      { id: 'sibling-folder', parent: 'root', items: [] },
      { id: 'sibling-leaf', parent: 'sibling-folder', to: '/sibling' },
      { id: 'top-level-leaf', to: '/top' },
    ];

    const openIds = (nodes: INode[]) => nodes.filter(node => node.open).map(node => node.id);

    it('should open every folder above the selected node, however deep it is nested', () => {
      const nodes = buildNodes();

      openAncestors(
        nodes,
        nodes.find(node => node.id === 'leaf'),
      );

      expect(openIds(nodes)).toEqual(['root', 'folder', 'subfolder']);
    });

    it('should open only the direct parent when the selected node is one level deep', () => {
      const nodes = buildNodes();

      openAncestors(
        nodes,
        nodes.find(node => node.id === 'sibling-leaf'),
      );

      expect(openIds(nodes)).toEqual(['root', 'sibling-folder']);
    });

    it('should not open anything when the selected node has no parent', () => {
      const nodes = buildNodes();

      openAncestors(
        nodes,
        nodes.find(node => node.id === 'top-level-leaf'),
      );

      expect(openIds(nodes)).toEqual([]);
    });

    it('should not open anything when there is no selected node', () => {
      const nodes = buildNodes();

      openAncestors(nodes, undefined);

      expect(openIds(nodes)).toEqual([]);
    });

    it('should stop at a parent that is not in the list', () => {
      const nodes: INode[] = [
        { id: 'folder', parent: 'missing', items: [] },
        { id: 'leaf', parent: 'folder', to: '/leaf' },
      ];

      openAncestors(nodes, nodes[1]);

      expect(openIds(nodes)).toEqual(['folder']);
    });

    it('should not loop forever when the parents form a cycle', () => {
      const nodes: INode[] = [
        { id: 'a', parent: 'b', items: [] },
        { id: 'b', parent: 'a', items: [] },
        { id: 'leaf', parent: 'a', to: '/leaf' },
      ];

      openAncestors(nodes, nodes[2]);

      expect(openIds(nodes)).toEqual(['a', 'b']);
    });
  });
});
