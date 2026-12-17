import { describe, expect, it } from 'vitest';
import { collectEntityItems, collectEntityReducers, EntityModule } from './registry';

const reducer = (state = { value: 1 }) => state;

const modules: Record<string, EntityModule> = {
  './zeta/index.ts': {
    default: { id: 'zeta', translateKey: 'global.menu.entities.zeta', to: '/zeta', authorities: ['ROLE_USER'] },
    reducer: { zeta: reducer },
  },
  './alpha/index.ts': {
    default: { id: 'alpha', translateKey: 'global.menu.entities.alpha', to: '/alpha', authorities: ['ROLE_ADMIN'] },
    reducer: { alpha: reducer },
  },
};

describe('entity registry', () => {
  it('collects the default export of every entity module, in path order', () => {
    expect(collectEntityItems(modules).map(item => item.id)).toEqual(['alpha', 'zeta']);
  });

  it('merges the reducers of every entity module', () => {
    const reducers = collectEntityReducers(modules);
    expect(Object.keys(reducers).sort()).toEqual(['alpha', 'zeta']);
    expect(reducers.alpha).toBe(reducer);
  });

  it('is empty without entities', () => {
    expect(collectEntityItems({})).toEqual([]);
    expect(collectEntityReducers({})).toEqual({});
  });
});
