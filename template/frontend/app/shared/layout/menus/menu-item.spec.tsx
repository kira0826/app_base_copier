import { MemoryRouter } from 'react-router';
import { Provider } from 'react-redux';
import { fireEvent, render, screen, waitFor } from '@testing-library/react';
import configureStore from 'redux-mock-store';

import { INode } from 'app/shared/util/menu-utils';
import MenuItem from './menu-item';

describe('MenuItem', () => {
  const mockStore = configureStore();

  const folder = (open: boolean): INode => ({
    id: 'folder',
    name: 'Folder',
    open,
    items: [{ id: 'child', name: 'Child', to: '/child' }],
  });

  const renderMenuItem = (node: INode) => {
    const store = mockStore({ menu: { open: true } });
    const ui = (current: INode) => (
      <Provider store={store}>
        <MemoryRouter>
          <MenuItem node={current} />
        </MemoryRouter>
      </Provider>
    );
    const result = render(ui(node));
    return { ...result, rerenderWith: (current: INode) => result.rerender(ui(current)) };
  };

  const isFolderExpanded = () => !document.querySelector('.MuiCollapse-root')?.classList.contains('MuiCollapse-hidden');

  it('should start collapsed when the folder is not open', () => {
    renderMenuItem(folder(false));

    expect(isFolderExpanded()).toBe(false);
  });

  it('should start expanded when the folder is open', () => {
    renderMenuItem(folder(true));

    expect(isFolderExpanded()).toBe(true);
  });

  it('should expand an already mounted folder when its node becomes open', () => {
    const { rerenderWith } = renderMenuItem(folder(false));

    rerenderWith(folder(true));

    expect(isFolderExpanded()).toBe(true);
  });

  it('should let the user collapse a folder that was opened by the selection', async () => {
    const { rerenderWith } = renderMenuItem(folder(false));
    rerenderWith(folder(true));

    fireEvent.click(screen.getByText('Folder'));

    await waitFor(() => expect(isFolderExpanded()).toBe(false));
  });

  describe('nested folders', () => {
    const withSubfolder: INode = {
      id: 'root',
      name: 'Root',
      open: true,
      items: [
        { id: 'a', name: 'Page A', to: '/a' },
        {
          id: 'sub',
          name: 'Subfolder',
          items: [
            { id: 'b', name: 'Page B', to: '/b' },
            { id: 'c', name: 'Page C', to: '/c' },
          ],
        },
      ],
    };

    const subfolderCollapse = () => document.querySelectorAll('.MuiCollapse-root')[1];
    const isSubfolderExpanded = () => !subfolderCollapse().classList.contains('MuiCollapse-hidden');

    it('should keep a closed subfolder collapsed inside an open folder', () => {
      renderMenuItem(withSubfolder);

      expect(isSubfolderExpanded()).toBe(false);
    });

    it('should let the user open and close a subfolder on its own', async () => {
      renderMenuItem(withSubfolder);

      fireEvent.click(screen.getByText('Subfolder'));
      await waitFor(() => expect(isSubfolderExpanded()).toBe(true));

      fireEvent.click(screen.getByText('Subfolder'));
      await waitFor(() => expect(isSubfolderExpanded()).toBe(false));
    });

    it('should open every folder of a chain whose nodes are all marked as open', () => {
      const chain: INode = {
        id: 'root',
        name: 'Root',
        open: true,
        items: [{ id: 'sub', name: 'Subfolder', open: true, items: [{ id: 'b', name: 'Page B', to: '/b' }] }],
      };

      renderMenuItem(chain);

      expect(isSubfolderExpanded()).toBe(true);
    });
  });
});
