import { act, render, screen } from '@testing-library/react';

import { Translate, registerTranslations, resetTranslations, setCurrentLocale, setDefaultLocale, translate } from 'app/shared/i18n';

describe('i18n', () => {
  beforeEach(() => {
    resetTranslations();
    setDefaultLocale('es');
    registerTranslations('es', {
      global: { menu: { home: 'Inicio' } },
      health: { 'refresh.button': 'Refrescar' },
      greet: 'Hola {{ name }}',
    });
    registerTranslations('en', { global: { menu: { home: 'Home' } } });
  });

  it('translate returns the registered text for the current locale', () => {
    expect(translate('global.menu.home')).toBe('Inicio');
    setCurrentLocale('en');
    expect(translate('global.menu.home')).toBe('Home');
  });

  it('translate finds keys that contain dots', () => {
    expect(translate('health.refresh.button')).toBe('Refrescar');
    registerTranslations('es', { 'error.http.403': 'Prohibido' });
    expect(translate('error.http.403')).toBe('Prohibido');
  });

  it('translate interpolates params', () => {
    expect(translate('greet', { name: 'Ana' })).toBe('Hola Ana');
    registerTranslations('es', { count: '{{n}} elementos' });
    expect(translate('count', { n: 3 })).toBe('3 elementos');
  });

  it('translate leaves an absent param empty', () => {
    expect(translate('greet', {})).toBe('Hola ');
  });

  it('translate returns the not-found marker for a missing key', () => {
    expect(translate('nope.missing')).toBe('translation-not-found[nope.missing]');
  });

  it('translate returns empty text before any translation is loaded', () => {
    resetTranslations();
    expect(translate('global.menu.home')).toBe('');
  });

  it('registerTranslations deep-merges files of the same locale', () => {
    registerTranslations('es', { entities: { estudiante: { home: { title: 'Estudiantes' } } } });
    registerTranslations('es', { entities: { programa: { home: { title: 'Programas' } } } });
    expect(translate('entities.estudiante.home.title')).toBe('Estudiantes');
    expect(translate('entities.programa.home.title')).toBe('Programas');
  });

  it('Translate re-renders on locale change', () => {
    render(<Translate contentKey="global.menu.home" />);
    expect(screen.getByText('Inicio')).toBeTruthy();
    act(() => setCurrentLocale('en'));
    expect(screen.getByText('Home')).toBeTruthy();
  });

  it('Translate renders the given component and escapes markup', () => {
    registerTranslations('es', { bold: '<strong>x</strong>' });
    const { container } = render(<Translate contentKey="bold" component="p" />);
    expect(container.querySelector('p')?.textContent).toBe('<strong>x</strong>');
    expect(container.querySelector('strong')).toBeNull();
  });

  it('Translate interpolates params', () => {
    render(<Translate contentKey="greet" interpolate={{ name: 'Ana' }} />);
    expect(screen.getByText('Hola Ana').tagName).toBe('SPAN');
  });
});
