import { MemoryRouter } from 'react-router';
import { render, screen } from '@testing-library/react';
import configureStore from 'redux-mock-store';
import { Provider } from 'react-redux';

import { AUTHORITIES } from 'app/config/constants';
import AppRoutes, { Loading } from './routes';

vi.mock('app/modules/login/login-redirect', () => ({ default: () => <div>sign-in-page</div> }));
vi.mock('app/modules/login/logout', () => ({ default: () => <div>logout-page</div> }));
vi.mock('app/modules/home/home', () => ({ default: () => <div>home-page</div> }));
vi.mock('app/modules/administration', () => ({ default: () => <div>admin-page</div> }));
// The guard of the unknown routes is what is under test here, not the entity screens: loading them would pull every screen of the app into the coverage report
vi.mock('app/entities/routes', () => ({ default: () => <div>entities-routes</div> }));

describe('AppRoutes', () => {
  const mockStore = configureStore();
  const renderAt = (path: string, authentication: object) =>
    render(
      <Provider store={mockStore({ authentication })}>
        <MemoryRouter initialEntries={[path]}>
          <AppRoutes />
        </MemoryRouter>
      </Provider>,
    );

  const signedOut = { isAuthenticated: false, sessionHasBeenFetched: true, account: {} };
  const signedIn = { isAuthenticated: true, sessionHasBeenFetched: true, account: { authorities: [AUTHORITIES.USER] } };

  it('sends an unauthenticated user from an unknown route to sign-in instead of the entities routes', () => {
    renderAt('/404', signedOut);

    expect(screen.getByText('sign-in-page')).toBeDefined();
    expect(screen.queryByText('entities-routes')).toBeNull();
  });

  it('sends an unauthenticated user from a nested unknown route to sign-in', () => {
    renderAt('/x/y', signedOut);

    expect(screen.getByText('sign-in-page')).toBeDefined();
  });

  it('lets an authenticated user through to the entities routes on an unknown route', () => {
    renderAt('/x', signedIn);

    expect(screen.getByText('entities-routes')).toBeDefined();
  });
});

describe('Loading', () => {
  afterEach(() => {
    document.body.style.overflow = '';
  });

  it('blocks the body scroll while mounted', () => {
    render(<Loading />);

    expect(document.body.style.overflow).toBe('hidden');
  });

  it('restores the overflow the body had before instead of forcing auto', () => {
    document.body.style.overflow = 'scroll';
    const { unmount } = render(<Loading />);

    unmount();

    expect(document.body.style.overflow).toBe('scroll');
  });
});
