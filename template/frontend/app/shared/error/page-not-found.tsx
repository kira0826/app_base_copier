import Grid from '@mui/material/Grid';
import Typography from '@mui/material/Typography';
import { Theme } from '@mui/material/styles';
import { Translate } from 'app/shared/i18n';
import { BrandIcon } from '../layout/header/header-components';

const PageNotFound = () => {
  return (
    <Grid
      container
      sx={{
        gap: { xs: 2, sm: 4 },
        flexDirection: 'column',
        alignItems: 'center',
        justifyContent: 'center',
        flexGrow: 1,
        padding: { xs: 2, sm: 4 },
        margin: { xs: -2, sm: -4 },
        backgroundColor: (theme: Theme) => theme.palette.background.paper,
      }}
    >
      <BrandIcon type="logo" color="true" sx={{ height: 75 }} />
      <img
        src="content/images/404.png"
        alt="Page not found"
        style={{ width: '100%', maxWidth: '1000px', minHeight: '150px', maxHeight: '45vh', objectFit: 'contain' }}
      />
      <Typography variant="h5" align="center" sx={{ fontWeight: 'bold' }}>
        <Translate contentKey="error.http.404">Sorry, the page you are looking for does not exist.</Translate>
      </Typography>
    </Grid>
  );
};

export default PageNotFound;
