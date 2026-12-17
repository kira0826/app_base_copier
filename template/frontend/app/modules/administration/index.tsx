import { Route } from 'react-router';
import ErrorBoundaryRoutes from 'app/shared/error/error-boundary-routes';
import Health from './health/health';
import Box from '@mui/material/Box';
import { Theme } from '@mui/material/styles';

const AdministrationRoutes = () => (
  <Box
    sx={{
      flexGrow: 1,
      padding: { xs: 2, sm: 4 },
      margin: { xs: -2, sm: -4 },
      backgroundColor: (theme: Theme) => theme.palette.background.paper,
    }}
  >
    <ErrorBoundaryRoutes>
      <Route path="health" element={<Health />} />
    </ErrorBoundaryRoutes>
  </Box>
);

export default AdministrationRoutes;
