import MenuItem from 'app/shared/layout/menus/menu-item';
import { HomeIcon, LogoutIcon } from 'app/shared/util/icons-loader';
import { INode, markSelection } from 'app/shared/util/menu-utils';
import { useLocation } from 'react-router';
import { resolveNodeFromPathname } from 'app/shared/util/url-utils';

const homeItem: INode = {
  id: 0,
  translateKey: 'global.menu.home',
  Icon: HomeIcon,
  to: '/',
  dataCy: 'home',
};

export const HomeItem = () => {
  const location = useLocation();
  const selectedNode = resolveNodeFromPathname(location.pathname, [homeItem], 'full');
  markSelection(
    [homeItem],
    [selectedNode?.id, selectedNode?.parent].filter((id): id is string | number => id !== undefined),
  );
  return <MenuItem node={homeItem} menuColors />;
};

const logoutItem: INode = {
  id: 1,
  translateKey: 'global.menu.account.logout',
  Icon: LogoutIcon,
  to: '/logout',
  dataCy: 'logout',
};

export const LogoutItem = () => <MenuItem node={logoutItem} menuColors />;
