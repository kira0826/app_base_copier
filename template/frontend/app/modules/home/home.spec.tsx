import { MemoryRouter, Route, Routes } from 'react-router';
import { render, screen } from '@testing-library/react';

import { REDIRECT_URL } from 'app/shared/util/url-utils';
import Home from './home';

describe('Home', () => {
  const renderHome = () =>
    render(
      <MemoryRouter initialEntries={['/']}>
        <Routes>
          <Route path="/" element={<Home />} />
          <Route path="/account/settings" element={<div>settings-page</div>} />
        </Routes>
      </MemoryRouter>,
    );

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
});
