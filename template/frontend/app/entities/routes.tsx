import { Route } from 'react-router';

import ErrorBoundaryRoutes from 'app/shared/error/error-boundary-routes';
import { entityItems, IEntity } from 'app/shared/layout/menus';
import PrivateRoute from 'app/shared/auth/private-route';
import PageNotFound from 'app/shared/error/page-not-found';

const EntitiesRoutes = () => {
  return (
    <ErrorBoundaryRoutes>
      {/* Folders only group other entries in the menu: they have neither a path nor a component.
          Each entity owns the subroutes below its path (list, new, :id, :id/edit, :id/delete). */}
      {entityItems
        .filter((entity): entity is IEntity & Required<Pick<IEntity, 'to' | 'Component'>> => Boolean(entity.to && entity.Component))
        .map(({ id, to, authorities, Component }) => (
          <Route
            key={id}
            path={`${to.replace(/^\//, '')}/*`}
            element={
              <PrivateRoute hasAnyAuthorities={authorities}>
                <Component />
              </PrivateRoute>
            }
          />
        ))}
      <Route path="*" element={<PageNotFound />} />
    </ErrorBoundaryRoutes>
  );
};

export default EntitiesRoutes;
