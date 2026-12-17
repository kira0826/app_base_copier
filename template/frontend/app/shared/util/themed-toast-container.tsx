import { ToastContainer } from 'react-toastify';
import GlobalStyles from '@mui/material/GlobalStyles';
import { useColorScheme, useTheme } from '@mui/material/styles';

/**
 * The toasts with the colors, font and mode of the MUI theme. The variables go on the container instead of `:root`, where the
 * stylesheet of react-toastify, loaded later, would win.
 */
export const ThemedToastContainer = () => {
  const theme = useTheme();
  const { mode, systemMode } = useColorScheme();
  const resolvedMode = (mode === 'system' ? systemMode : mode) ?? 'light';

  return (
    <>
      <GlobalStyles
        styles={{
          '.toastify-container': {
            '--toastify-toast-bd-radius': '0',
            '--toastify-font-family': theme.typography.fontFamily,
            '--toastify-color-light': theme.palette.background.paper,
            '--toastify-color-dark': theme.palette.background.paper,
            '--toastify-text-color-light': theme.palette.text.primary,
            '--toastify-text-color-dark': theme.palette.text.primary,
            // The icons, bars and spinner take these colors from variables react-toastify sets on :root out of its own colors:
            // a variable built from another is worked out where it is declared, so they are declared here again
            '--toastify-color-info': theme.palette.info.main,
            '--toastify-color-success': theme.palette.success.main,
            '--toastify-color-warning': theme.palette.warning.main,
            '--toastify-color-error': theme.palette.error.main,
            '--toastify-icon-color-info': theme.palette.info.main,
            '--toastify-icon-color-success': theme.palette.success.main,
            '--toastify-icon-color-warning': theme.palette.warning.main,
            '--toastify-icon-color-error': theme.palette.error.main,
            '--toastify-color-progress-info': theme.palette.info.main,
            '--toastify-color-progress-success': theme.palette.success.main,
            '--toastify-color-progress-warning': theme.palette.warning.main,
            '--toastify-color-progress-error': theme.palette.error.main,
            '--toastify-color-progress-light': theme.palette.primary.main,
            '--toastify-color-progress-dark': theme.palette.primary.main,
            '--toastify-spinner-color': theme.palette.info.main,
            '--toastify-spinner-color-empty-area': theme.palette.divider,
            // A toast keeps the theme it was shown with, so the close button follows the text of the current mode instead
            '.Toastify__close-button': { color: theme.palette.text.primary },
          },
        }}
      />
      <ToastContainer theme={resolvedMode} position="top-right" className="toastify-container" toastClassName="toastify-toast" />
    </>
  );
};
