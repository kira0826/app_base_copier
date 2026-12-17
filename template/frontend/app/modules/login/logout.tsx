import { useEffect } from 'react';

import { useAppDispatch, useAppSelector } from 'app/config/store';
import { logout } from 'app/shared/reducers/authentication';
import { Loading } from 'app/routes';

export const Logout = () => {
  const logoutUrl = useAppSelector(state => state.authentication.logoutUrl);
  const dispatch = useAppDispatch();

  useEffect(() => {
    dispatch(logout());
  }, []);

  useEffect(() => {
    if (logoutUrl) globalThis.location.href = logoutUrl;
  }, [logoutUrl]);

  return <Loading />;
};

export default Logout;
