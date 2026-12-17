import { getInterpolateFromHeaders, getMessageFromHeaders } from './headers';

describe('headers', () => {
  describe('getMessageFromHeaders', () => {
    it('should extract alert, error and decoded params regardless of the header prefix and case', () => {
      const message = getMessageFromHeaders({
        'X-App-Alert': 'foo.created',
        'x-app-error': 'foo.failed',
        'X-App-Params': 'foo+bar%21',
        expires: '0',
      });

      expect(message).toEqual({ alert: 'foo.created', error: 'foo.failed', param: 'foo bar!' });
    });

    it('should return undefined fields when there are no message headers', () => {
      expect(getMessageFromHeaders({ expires: '0' })).toEqual({ alert: undefined, error: undefined, param: undefined });
    });

    it('should accept a header with a single value in an array', () => {
      expect(getMessageFromHeaders({ 'app-alert': ['foo.created'] }).alert).toBe('foo.created');
    });

    it('should reject a header with multiple values', () => {
      expect(() => getMessageFromHeaders({ 'app-alert': ['a', 'b'] })).toThrow(TypeError);
    });

    it('should reject a header whose value is not a string', () => {
      expect(() => getMessageFromHeaders({ 'app-error': 42 })).toThrow('Header value is not a string');
    });
  });

  describe('getInterpolateFromHeaders', () => {
    it('should parse the params header as json', () => {
      expect(getInterpolateFromHeaders({ 'app-params': encodeURIComponent('{"entityName":"foo"}') })).toEqual({ entityName: 'foo' });
    });

    it('should return an empty object when there is no params header', () => {
      expect(getInterpolateFromHeaders({ 'app-alert': 'foo.created' })).toEqual({});
    });

    it('should throw when the params header is not json', () => {
      expect(() => getInterpolateFromHeaders({ 'app-params': 'foo' })).toThrow();
    });
  });
});
