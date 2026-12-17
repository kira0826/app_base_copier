import { Route } from 'react-router';
import ErrorBoundaryRoutes from 'app/shared/error/error-boundary-routes';
import Logs from './logs/logs';
import Health from './health/health';
import Metrics from './metrics/metrics';
import Configuration from './configuration/configuration';
import Docs from './docs/docs';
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
      <Route path="metrics" element={<Metrics />} />
      <Route path="configuration" element={<Configuration />} />
      <Route path="logs" element={<Logs />} />
      <Route path="docs" element={<Docs />} />
    </ErrorBoundaryRoutes>
  </Box>
);

export default AdministrationRoutes;
