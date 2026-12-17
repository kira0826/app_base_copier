import { cleanEntity, mapIdList, overrideSortStateWithQueryParams, overridePaginationStateWithQueryParams } from './entity-utils';

describe('Entity utils', () => {
  describe('cleanEntity', () => {
    it('should not remove fields with an id', () => {
      const entityA = {
        a: {
          id: 5,
        },
      };
      const entityB = {
        a: {
          id: '5',
        },
      };

      expect(cleanEntity({ ...entityA })).toEqual(entityA);
      expect(cleanEntity({ ...entityB })).toEqual(entityB);
    });

    it('should remove fields with an empty id', () => {
      const entity = {
        a: {
          id: '',
        },
      };

      expect(cleanEntity({ ...entity })).toEqual({});
    });

    it('should not remove fields that are not objects', () => {
      const entity = {
        a: '',
        b: 5,
        c: [],
        d: '5',
      };

      expect(cleanEntity({ ...entity })).toEqual(entity);
    });
  });

  describe('mapIdList', () => {
    it("should map ids no matter the element's type", () => {
      const ids = ['jhipster', '', 1, { key: 'value' }];

      expect(mapIdList(ids)).toEqual([{ id: 'jhipster' }, { id: 1 }, { id: { key: 'value' } }]);
    });

    it('should return an empty array', () => {
      const ids = [];

      expect(mapIdList(ids)).toEqual([]);
    });
  });

  describe('overrideSortStateWithQueryParams', () => {
    it('should update sort and order when sort query param is present', () => {
      const state = { sort: 'id', order: 'asc' };
      const search = '?sort=name,desc';
      expect(overrideSortStateWithQueryParams(state, search)).toEqual({ sort: 'name', order: 'desc' });
    });

    it('should retain sort state when sort query param is absent', () => {
      const state = { sort: 'id', order: 'asc' };
      const search = '?page=1';
      expect(overrideSortStateWithQueryParams(state, search)).toEqual(state);
    });
  });

  describe('overridePaginationStateWithQueryParams', () => {
    it('should update page and sort state when params are present', () => {
      const state = { activePage: 1, itemsPerPage: 10, sort: 'id', order: 'asc', totalItems: 0 };
      const search = '?page=3&sort=name,desc';
      expect(overridePaginationStateWithQueryParams(state, search)).toEqual({
        activePage: 3,
        itemsPerPage: 10,
        sort: 'name',
        order: 'desc',
        totalItems: 0,
      });
    });

    it('should retain pagination state when params are absent', () => {
      const state = { activePage: 1, itemsPerPage: 10, sort: 'id', order: 'asc', totalItems: 0 };
      const search = '';
      expect(overridePaginationStateWithQueryParams(state, search)).toEqual(state);
    });
  });
});
