import administration, { getSystemHealth } from './administration.reducer';

describe('Administration reducer', () => {
  it('initial state only tracks health', () => {
    const state = administration(undefined, { type: '' });
    expect(Object.keys(state).sort()).toEqual(['errorMessage', 'health', 'loading']);
    expect(state).toMatchObject({ loading: false, errorMessage: null, health: {} });
  });

  it('sets loading while health is requested', () => {
    expect(administration(undefined, { type: getSystemHealth.pending.type })).toMatchObject({ loading: true, errorMessage: null });
  });

  it('stores the health payload', () => {
    const data = { "Database(alias='default')": 'OK' };
    expect(administration(undefined, { type: getSystemHealth.fulfilled.type, payload: { data } })).toMatchObject({
      loading: false,
      health: data,
    });
  });

  it('keeps the error message when health fails', () => {
    const state = administration(undefined, { type: getSystemHealth.rejected.type, error: { message: 'boom' } });
    expect(state).toMatchObject({ loading: false, errorMessage: 'boom' });
  });
});
