import { MemoryRouter } from 'react-router';
import { Provider } from 'react-redux';
import { render } from '@testing-library/react';
import { ThemeProvider, createTheme } from '@mui/material/styles';
import configureStore from 'redux-mock-store';

import AdminMenu from './admin';

const theme = createTheme({
  palette: { yellow: { main: '#ffd100', dark: '#c9a500' }, black: { main: '#000', dark: '#111' } },
});

describe('AdminMenu', () => {
  it('admin menu lists only health', () => {
    const store = configureStore()({ menu: { open: true } });
    const { container } = render(
      <Provider store={store}>
        <ThemeProvider theme={theme}>
          <MemoryRouter initialEntries={['/admin/health']}>
            <AdminMenu />
          </MemoryRouter>
        </ThemeProvider>
      </Provider>,
    );
    const items = [...container.querySelectorAll('[data-cy]')].map(el => el.getAttribute('data-cy')).filter(id => id !== 'adminMenu');
    expect(items).toEqual(['health']);
  });
});
