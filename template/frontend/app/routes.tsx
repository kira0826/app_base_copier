import { useEffect, useState } from 'react';
import { Route } from 'react-router';

import loadable from '@loadable/component';

import LoginRedirect from 'app/modules/login/login-redirect';
import Logout from 'app/modules/login/logout';
import Home from 'app/modules/home/home';
import PrivateRoute from 'app/shared/auth/private-route';
import ErrorBoundaryRoutes from 'app/shared/error/error-boundary-routes';
import EntitiesRoutes from 'app/entities/routes';
import { AUTHORITIES } from 'app/config/constants';

const LOADING_TIMEOUT_MS = 15000;

export const Loading = () => {
  const [failed, setFailed] = useState(false);

  useEffect(() => {
    const previousOverflow = document.body.style.overflow;
    document.body.style.overflow = 'hidden';
    const timeoutId = setTimeout(() => setFailed(true), LOADING_TIMEOUT_MS);
    return () => {
      document.body.style.overflow = previousOverflow;
      clearTimeout(timeoutId);
    };
  }, []);

  if (failed) {
    return (
      <div className="app-loading app-loading--failed">
        <img src="content/images/icon-icesi-color.svg" className="lds-icesi" alt="" />
        <h1>Servicio no disponible</h1>
        <p>No pudimos cargar esta aplicación en este momento, intenta de nuevo más tarde.</p>
        <button type="button" onClick={() => globalThis.location.reload()}>
          Reintentar
        </button>
      </div>
    );
  }

  return (
    <div className="app-loading">
      <img src="content/images/icon-icesi-color.svg" className="lds-icesi" alt="loading" />
    </div>
  );
};

const Admin = loadable(() => import(/* webpackChunkName: "administration" */ 'app/modules/administration'), {
  fallback: <div>loading ...</div>,
});

const AppRoutes = () => {
  return (
    <div className="view-routes" style={{ height: '100%', display: 'flex', flexDirection: 'column' }}>
      <ErrorBoundaryRoutes>
        <Route
          index
          element={
            <PrivateRoute hasAnyAuthorities={[AUTHORITIES.USER]}>
              <Home />
            </PrivateRoute>
          }
        />
        <Route path="sign-in" element={<LoginRedirect />} />
        <Route path="logout" element={<Logout />} />
        <Route
          path="admin/*"
          element={
            <PrivateRoute hasAnyAuthorities={[AUTHORITIES.ADMIN]}>
              <Admin />
            </PrivateRoute>
          }
        />
        <Route
          path="*"
          element={
            <PrivateRoute hasAnyAuthorities={[AUTHORITIES.USER]}>
              <EntitiesRoutes />
            </PrivateRoute>
          }
        />
      </ErrorBoundaryRoutes>
    </div>
  );
};

export default AppRoutes;
