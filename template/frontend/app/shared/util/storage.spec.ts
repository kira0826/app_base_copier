import { Storage } from 'app/shared/util/storage';

describe('Storage.session', () => {
  beforeEach(() => sessionStorage.clear());

  it('returns the default when the key is absent', () => {
    expect(Storage.session.get('locale', 'es')).toBe('es');
  });

  it('round-trips strings and objects', () => {
    Storage.session.set('locale', 'en');
    Storage.session.set('obj', { a: 1 });
    expect(Storage.session.get('locale')).toBe('en');
    expect(Storage.session.get('obj')).toEqual({ a: 1 });
  });

  it('reads values stored as JSON by earlier versions and raw strings', () => {
    sessionStorage.setItem('locale', '"en"');
    expect(Storage.session.get('locale', 'es')).toBe('en');
    sessionStorage.setItem('raw', 'en');
    expect(Storage.session.get('raw')).toBe('en');
  });

  it('removes a key', () => {
    Storage.session.set('locale', 'en');
    Storage.session.remove('locale');
    expect(Storage.session.get('locale', 'es')).toBe('es');
  });
});
