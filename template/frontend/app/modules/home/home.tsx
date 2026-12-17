import { useEffect } from 'react';
import { useNavigate } from 'react-router';

import { REDIRECT_URL } from 'app/shared/util/url-utils';

export const Home = () => {
  const navigate = useNavigate();

  useEffect(() => {
    const redirectURL = localStorage.getItem(REDIRECT_URL);
    if (redirectURL) {
      localStorage.removeItem(REDIRECT_URL);
      void navigate(redirectURL);
    }
  }, [navigate]);

  return <></>;
};

export default Home;
