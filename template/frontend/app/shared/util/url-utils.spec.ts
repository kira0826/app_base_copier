import { INode } from './menu-utils';
import { resolveNodeFromPathname } from './url-utils';

describe('resolveNodeFromPathname', () => {
  const home: INode = { id: 'home', name: 'Home', to: '/' };
  const catalogs: INode = { id: 'catalogs', name: 'Catalogs', to: '/catalogs' };
  const config: INode = { id: 'config', name: 'Config', to: '/config' };
  const blocks: INode = { id: 'blocks', name: 'Blocks', to: '/config/blocks' };
  const folder: INode = { id: 'folder', name: 'Folder' };
  const nodes = [home, catalogs, config, blocks, folder];

  const resolve = (pathname: string, list: INode[] = nodes) => resolveNodeFromPathname(pathname, list)?.id;

  describe('exact match', () => {
    it('should resolve the node whose path is the pathname', () => {
      expect(resolve('/catalogs')).toBe('catalogs');
    });

    it('should resolve the root only for "/"', () => {
      expect(resolve('/')).toBe('home');
      expect(resolve('/unknown')).toBeUndefined();
    });

    it('should ignore a trailing slash and repeated slashes', () => {
      expect(resolve('/catalogs/')).toBe('catalogs');
      expect(resolve('//catalogs')).toBe('catalogs');
    });

    it('should ignore the query string and the hash', () => {
      expect(resolve('/catalogs?page=2&sort=name')).toBe('catalogs');
      expect(resolve('/catalogs#section')).toBe('catalogs');
      expect(resolve('/catalogs?page=2#section')).toBe('catalogs');
      expect(resolve('/?tab=1')).toBe('home');
    });
  });

  describe('child routes', () => {
    it('should resolve a child route to the node it hangs from', () => {
      expect(resolve('/catalogs/12')).toBe('catalogs');
      expect(resolve('/catalogs/12/edit')).toBe('catalogs');
      expect(resolve('/catalogs/12/edit?tab=2')).toBe('catalogs');
    });

    it('should never resolve a child route to the root', () => {
      expect(resolve('/anything/else')).toBeUndefined();
    });

    it('should not match a sibling whose path only starts the same way', () => {
      expect(resolve('/catalogs-old')).toBeUndefined();
      expect(resolve('/catalogsX/1')).toBeUndefined();
    });

    it('should not confuse ids that start with the same characters', () => {
      const chat1: INode = { id: 'chat-1', to: '/chat/1' };
      const chat12: INode = { id: 'chat-12', to: '/chat/12' };

      expect(resolve('/chat/12', [chat1, chat12])).toBe('chat-12');
      expect(resolve('/chat/1', [chat1, chat12])).toBe('chat-1');
      expect(resolve('/chat/123', [chat1, chat12])).toBeUndefined();
    });
  });

  describe('priority', () => {
    it('should prefer the exact match over a shorter parent path', () => {
      expect(resolve('/config')).toBe('config');
      expect(resolve('/config/blocks')).toBe('blocks');
    });

    it('should prefer the longest parent path for a child route', () => {
      expect(resolve('/config/blocks/5')).toBe('blocks');
      expect(resolve('/config/other')).toBe('config');
    });

    it('should not depend on the order of the nodes', () => {
      expect(resolve('/config/blocks/5', [blocks, config])).toBe('blocks');
      expect(resolve('/config/blocks/5', [config, blocks])).toBe('blocks');
    });
  });

  describe('exact option', () => {
    const chat: INode = { id: 'chat', to: '/chat', exact: true };

    it('should resolve the node on its own path', () => {
      expect(resolve('/chat', [chat])).toBe('chat');
      expect(resolve('/chat?thread=1', [chat])).toBe('chat');
    });

    it('should not resolve it for child routes', () => {
      expect(resolve('/chat/12', [chat])).toBeUndefined();
    });
  });

  describe('nodes without path', () => {
    it('should skip folders and nodes that only have a click handler', () => {
      const action: INode = { id: 'action', onClick: () => undefined };

      expect(resolve('/', [folder, action])).toBeUndefined();
      expect(resolve('/x', [folder, action])).toBeUndefined();
    });

    it('should return undefined for an empty list', () => {
      expect(resolve('/catalogs', [])).toBeUndefined();
    });
  });

  describe('document title', () => {
    afterEach(() => {
      document.title = 'App';
    });

    it('should leave the title alone with the "none" strategy', () => {
      document.title = 'App';

      resolveNodeFromPathname('/catalogs', nodes, 'none');

      expect(document.title).toBe('App');
    });

    it('should compose parent, node and app titles with the "full" strategy for a child route', () => {
      document.title = 'App';
      const parent: INode = { id: 'p', name: 'Parent' };
      const child: INode = { id: 'c', name: 'Child', to: '/parent/child', parent: 'p' };

      resolveNodeFromPathname('/parent/child/7', [parent, child], 'full');

      expect(document.title).toBe('Parent | Child | App');
    });

    it('should reset to the app title with the "default" strategy', () => {
      document.title = 'Child | App';

      resolveNodeFromPathname('/catalogs', nodes, 'default');

      expect(document.title).toBe('App');
    });
  });
});
