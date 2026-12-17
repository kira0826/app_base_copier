import { AxiosError } from 'axios';
import { isRejectedAction, isPendingAction, isFulfilledAction, serializeAxiosError, createEntitySlice } from './reducer.utils';

describe('Reducer utils', () => {
  describe('action matchers', () => {
    it('isRejectedAction should return true for rejected actions', () => {
      expect(isRejectedAction({ type: 'test/rejected' })).toBe(true);
      expect(isRejectedAction({ type: 'test/fulfilled' })).toBe(false);
    });

    it('isPendingAction should return true for pending actions', () => {
      expect(isPendingAction({ type: 'test/pending' })).toBe(true);
      expect(isPendingAction({ type: 'test/fulfilled' })).toBe(false);
    });

    it('isFulfilledAction should return true for fulfilled actions', () => {
      expect(isFulfilledAction({ type: 'test/fulfilled' })).toBe(true);
      expect(isFulfilledAction({ type: 'test/pending' })).toBe(false);
    });
  });

  describe('serializeAxiosError', () => {
    it('should handle primitive values', () => {
      expect(serializeAxiosError('simple error')).toEqual({ message: 'simple error' });
    });

    it('should extract common error properties from object', () => {
      const err = { name: 'Error', message: 'Something failed', code: 'ERR_BAD_REQUEST' };
      expect(serializeAxiosError(err)).toEqual({ name: 'Error', message: 'Something failed', code: 'ERR_BAD_REQUEST' });
    });

    it('should keep axios errors untouched', () => {
      const err = new AxiosError('Request failed', 'ERR_BAD_REQUEST');
      expect(serializeAxiosError(err)).toBe(err);
    });
  });

  describe('createEntitySlice', () => {
    it('should create slice with reset reducer', () => {
      const initialState = {
        loading: false,
        errorMessage: null,
        entities: [],
        entity: {},
        updating: false,
        updateSuccess: false,
      };

      const slice = createEntitySlice({
        name: 'testEntity',
        initialState,
      });

      const reducer = slice.reducer;
      const modifiedState = { ...initialState, loading: true };
      expect(reducer(modifiedState, slice.actions.reset())).toEqual(initialState);
    });
  });
});
