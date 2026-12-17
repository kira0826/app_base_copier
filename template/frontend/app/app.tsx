import 'app/config/dayjs';
import 'app/app.scss';

import { useEffect } from 'react';
import { BrowserRouter } from 'react-router';

import { useAppDispatch, useAppSelector } from 'app/config/store';
import { ThemedToastContainer } from 'app/shared/util/themed-toast-container';
import { getSession } from 'app/shared/reducers/authentication';
import { getProfile } from 'app/shared/reducers/application-profile';
import Header, { paddingTop } from 'app/shared/layout/header/header';
import Footer from 'app/shared/layout/footer/footer';
import ErrorBoundary from 'app/shared/error/error-boundary';
import AppRoutes, { Loading } from 'app/routes';
import Box from '@mui/material/Box';
import Container from '@mui/material/Container';
import CssBaseline from '@mui/material/CssBaseline';
import GlobalStyles from '@mui/material/GlobalStyles';
import { createTheme, ThemeProvider, PaletteOptions } from '@mui/material/styles';
import useMediaQuery from '@mui/material/useMediaQuery';
import { useTouch } from 'app/shared/util/touch-utils';
import { setTemporary } from 'app/shared/layout/menus/menu.reducer';
import { ThemeSync } from 'app/shared/util/theme-sync';

declare module '@mui/material/styles' {
  interface Palette {
    black: Palette['primary'];
    purple: Palette['primary'];
    orange: Palette['primary'];
    green: Palette['primary'];
    yellow: Palette['primary'];
  }

  interface PaletteOptions {
    black?: PaletteOptions['primary'];
    purple?: PaletteOptions['primary'];
    orange?: PaletteOptions['primary'];
    green?: PaletteOptions['primary'];
    yellow?: PaletteOptions['primary'];
  }
}

declare module '@mui/material/Chip' {
  interface ChipPropsColorOverrides {
    black: true;
    purple: true;
    orange: true;
    green: true;
    yellow: true;
  }
}

/** The Icesi green, used for the secondary color and for success. */
const icesiGreen = { main: '#4cb979', dark: '#368b5b', contrastText: '#ffffff' };

/** The Icesi orange, used for warnings too. */
const icesiOrange = { main: '#E9683B', dark: '#b44d29', contrastText: '#ffffff' };

const sharedPalette: PaletteOptions = {
  primary: {
    main: '#5454e9',
    contrastText: '#ffffff',
  },
  secondary: { main: icesiGreen.main, contrastText: icesiGreen.contrastText },
  success: icesiGreen,
  warning: icesiOrange,
  black: {
    light: '#333333',
    main: '#000000',
    dark: '#333333',
    contrastText: '#ffffff',
  },
  purple: {
    main: '#865FF0',
    dark: '#5e3ebd',
    contrastText: '#ffffff',
  },
  orange: icesiOrange,
  green: {
    main: '#4CB979',
    dark: '#368b5b',
    contrastText: '#ffffff',
  },
  yellow: {
    main: '#E4EB60',
    dark: '#b0b93b',
    contrastText: '#000000',
  },
};

const baseHref = document.querySelector('base')?.getAttribute('href')?.replace(/\/$/, '') || '';

export const App = () => {
  const dispatch = useAppDispatch();

  useEffect(() => {
    dispatch(getSession());
    dispatch(getProfile());
  }, [dispatch]);

  const isAuthenticated = useAppSelector(state => state.authentication.isAuthenticated);
  const currentLocale = useAppSelector(state => state.locale.currentLocale);
  const ribbonEnv = useAppSelector(state => state.applicationProfile.ribbonEnv);
  const isInProduction = useAppSelector(state => state.applicationProfile.inProduction);

  useEffect(() => {
    if (currentLocale) {
      document.documentElement.lang = currentLocale;
    }
  }, [currentLocale]);

  const theme = createTheme({
    colorSchemes: {
      light: {
        palette: {
          ...sharedPalette,
          background: {
            default: '#E5E5F5',
          },
          action: {
            hover: '#E5E5F5',
          },
        },
      },
      dark: {
        palette: {
          ...sharedPalette,
        },
      },
    },
    typography: {
      fontFamily: 'Plus Jakarta Sans, sans-serif',
    },
    components: {
      MuiContainer: {
        defaultProps: {
          maxWidth: false,
        },
        styleOverrides: {
          root: {
            margin: 0,
          },
        },
      },
      MuiListItemIcon: {
        styleOverrides: {
          root: {
            minWidth: 0,
            paddingRight: '1rem',
          },
        },
      },
      MuiPaper: {
        styleOverrides: {
          root: {
            borderRadius: '0',
          },
        },
      },
      MuiOutlinedInput: {
        styleOverrides: {
          root: {
            borderRadius: '0',
          },
        },
      },
      MuiButton: {
        styleOverrides: {
          root: {
            borderRadius: '0',
          },
        },
      },
      MuiDivider: {
        styleOverrides: {
          root: {
            opacity: 1,
          },
        },
      },
    },
  });

  const small = useMediaQuery(theme.breakpoints.down('md'));
  const touch = useTouch();

  useEffect(() => {
    dispatch(setTemporary(small || touch));
  }, [dispatch, small, touch]);

  const temporary = useAppSelector(state => state.menu.temporary);

  return (
    <BrowserRouter basename={baseHref}>
      {!isAuthenticated && <Loading />}
      <ThemeProvider theme={theme}>
        <ThemeSync />
        <CssBaseline />
        <GlobalStyles
          styles={{
            /* Firefox */
            '@-moz-document url-prefix()': {
              '*': {
                scrollbarWidth: 'thin',
                scrollbarColor: `${theme.palette.secondary.main} ${theme.palette.background.default}`,
              },
            },
            '@media (hover: hover)': {
              /* Chrome, Edge, Safari */
              '::-webkit-scrollbar': {
                width: '5px',
                height: '5px',
              },
              '::-webkit-scrollbar-thumb': {
                backgroundColor: `${theme.palette.secondary.main}`,
              },
              '::-webkit-scrollbar-thumb:hover': {
                backgroundColor: `${theme.palette.secondary.dark}`,
              },
              '::-webkit-scrollbar-track': {
                backgroundColor: `${theme.palette.background.default}`,
              },
            },
            '.modal': {
              [theme.breakpoints.down('md')]: {
                top: paddingTop,
              },
            },
          }}
        />
        <Container
          disableGutters
          className="app-container"
          sx={{
            display: 'flex',
            flexDirection: 'column',
            minWidth: '315px',
            minHeight: '100vh',
            paddingTop: { xs: paddingTop, md: temporary ? paddingTop : 0 },
          }}
        >
          <div style={{ display: 'flex', flexGrow: 1, width: '100%' }}>
            <ThemedToastContainer />
            <ErrorBoundary>
              <Header ribbonEnv={ribbonEnv} isInProduction={isInProduction} />
            </ErrorBoundary>
            <div style={{ display: 'flex', flexDirection: 'column', flexGrow: 1, overflow: 'hidden' }}>
              <Box
                component="main"
                sx={{
                  display: 'flex',
                  flexDirection: 'column',
                  minHeight: { xs: `calc(100vh - ${paddingTop})`, md: temporary ? `calc(100vh - ${paddingTop})` : '100vh' },
                  overflowX: 'hidden',
                  position: 'relative',
                }}
              >
                <Container
                  style={{
                    backgroundColor: theme.palette.primary.main,
                    position: 'absolute',
                    height: '200px',
                    width: '100%',
                    zIndex: -1,
                  }}
                />
                <Container
                  sx={{
                    backgroundColor: 'transparent',
                    padding: { xs: 2, sm: 4 },
                    display: 'flex',
                    flexDirection: 'column',
                    flexGrow: 1,
                  }}
                >
                  <ErrorBoundary>
                    <AppRoutes />
                  </ErrorBoundary>
                </Container>
              </Box>
              <Footer />
            </div>
          </div>
        </Container>
      </ThemeProvider>
    </BrowserRouter>
  );
};

export default App;
