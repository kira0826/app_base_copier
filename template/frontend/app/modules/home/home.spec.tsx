import { MemoryRouter, Route, Routes } from 'react-router';
import { Provider } from 'react-redux';
import { render, screen } from '@testing-library/react';
import configureStore from 'redux-mock-store';

import { registerTranslations, resetTranslations, setCurrentLocale } from 'app/shared/i18n';
import { REDIRECT_URL } from 'app/shared/util/url-utils';
import { APP_TITLE } from 'app/config/project';
import homeEs from '../../../i18n/es/home.json';
import Home from './home';

describe('Home', () => {
  const renderHome = (account: Record<string, unknown> = {}) =>
    render(
      <Provider store={configureStore()({ authentication: { account } })}>
        <MemoryRouter initialEntries={['/']}>
          <Routes>
            <Route path="/" element={<Home />} />
            <Route path="/account/settings" element={<div>settings-page</div>} />
          </Routes>
        </MemoryRouter>
      </Provider>,
    );

  beforeEach(() => {
    resetTranslations();
    registerTranslations('es', homeEs);
    setCurrentLocale('es');
  });

  afterEach(() => localStorage.clear());

  it('navigates to the URL saved before login and forgets it', async () => {
    localStorage.setItem(REDIRECT_URL, '/account/settings');

    renderHome();

    expect(await screen.findByText('settings-page')).toBeDefined();
    expect(localStorage.getItem(REDIRECT_URL)).toBeNull();
  });

  it('stays on home when no URL was saved before login', () => {
    renderHome();

    expect(screen.queryByText('settings-page')).toBeNull();
  });

  it('home greets with the project name', () => {
    renderHome();

    expect(screen.getByRole('heading', { level: 1 }).textContent).toBe(`Bienvenido a ${APP_TITLE}`);
  });

  it('home names the signed-in user', () => {
    renderHome({ login: 'admin' });

    expect(screen.getByText('Está conectado como "admin".')).toBeDefined();
  });

  it('home has no external links', () => {
    const { container } = renderHome({ login: 'admin' });

    expect(container.querySelectorAll('a[href^="http"]')).toHaveLength(0);
  });
});
