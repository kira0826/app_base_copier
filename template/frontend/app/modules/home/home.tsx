import { useEffect } from 'react';
import { useNavigate } from 'react-router';
import Box from '@mui/material/Box';
import Typography from '@mui/material/Typography';

import { useAppSelector } from 'app/config/store';
import { APP_TITLE } from 'app/config/project';
import { Translate } from 'app/shared/i18n';
import { REDIRECT_URL } from 'app/shared/util/url-utils';

export const Home = () => {
  const navigate = useNavigate();
  const account = useAppSelector(state => state.authentication.account);

  useEffect(() => {
    const redirectURL = localStorage.getItem(REDIRECT_URL);
    if (redirectURL) {
      localStorage.removeItem(REDIRECT_URL);
      void navigate(redirectURL);
    }
  }, [navigate]);

  return (
    <Box sx={{ padding: 2 }}>
      <Typography variant="h4" component="h1" gutterBottom>
        <Translate contentKey="home.title" interpolate={{ name: APP_TITLE }} />
      </Typography>
      <Typography variant="subtitle1">
        <Translate contentKey="home.subtitle" />
      </Typography>
      {account?.login ? (
        <Typography variant="body1" sx={{ marginTop: 2 }}>
          <Translate contentKey="home.logged.message" interpolate={{ username: account.login }} />
        </Typography>
      ) : null}
    </Box>
  );
};

export default Home;
