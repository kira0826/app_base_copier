import MenuItem from 'app/shared/layout/menus/menu-item';
import { AdminPanelSettingsIcon, VitalSignsIcon } from 'app/shared/util/icons-loader';
import { useLocation } from 'react-router';
import { resolveNodeFromPathname } from 'app/shared/util/url-utils';
import { INode, markSelection } from 'app/shared/util/menu-utils';

const adminItems: INode[] = [
  {
    id: 3,
    translateKey: 'global.menu.admin.health',
    to: '/admin/health',
    Icon: VitalSignsIcon,
    dataCy: 'health',
  },
];

const adminNode: INode = {
  id: 1,
  translateKey: 'global.menu.admin.main',
  Icon: AdminPanelSettingsIcon,
  dataCy: 'adminMenu',
};

export const AdminMenu = (): React.JSX.Element => {
  const location = useLocation();

  adminNode.items = adminItems.map(item => ({ ...item, parent: adminNode.id }));

  const selectedNode = resolveNodeFromPathname(location.pathname, adminNode.items, 'full');

  markSelection(
    [adminNode, ...(adminNode.items || [])],
    [selectedNode?.id, selectedNode?.parent].filter((id): id is string | number => id !== undefined),
  );

  return <MenuItem node={adminNode} menuColors />;
};

export default AdminMenu;
