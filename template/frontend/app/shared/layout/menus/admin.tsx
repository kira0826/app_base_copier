import MenuItem from 'app/shared/layout/menus/menu-item';
import {
  AdminPanelSettingsIcon,
  AnalyticsIcon,
  DescriptionIcon,
  ListAltIcon,
  SettingsIcon,
  VitalSignsIcon,
} from 'app/shared/util/icons-loader';
import { useLocation } from 'react-router';
import { resolveNodeFromPathname } from 'app/shared/util/url-utils';
import { useAppSelector } from 'app/config/store';
import { INode, markSelection } from 'app/shared/util/menu-utils';

const adminItems: INode[] = [
  {
    id: 2,
    translateKey: 'global.menu.admin.metrics',
    to: '/admin/metrics',
    Icon: AnalyticsIcon,
    dataCy: 'metrics',
  },
  {
    id: 3,
    translateKey: 'global.menu.admin.health',
    to: '/admin/health',
    Icon: VitalSignsIcon,
    dataCy: 'health',
  },
  {
    id: 4,
    translateKey: 'global.menu.admin.configuration',
    to: '/admin/configuration',
    Icon: SettingsIcon,
    dataCy: 'configuration',
  },
  {
    id: 5,
    translateKey: 'global.menu.admin.logs',
    to: '/admin/logs',
    Icon: ListAltIcon,
    dataCy: 'logs',
  },
];

const openAPIItem: INode = {
  id: 6,
  translateKey: 'global.menu.admin.apidocs',
  to: '/admin/docs',
  Icon: DescriptionIcon,
  dataCy: 'docs',
};

const adminNode: INode = {
  id: 1,
  translateKey: 'global.menu.admin.main',
  Icon: AdminPanelSettingsIcon,
  dataCy: 'adminMenu',
};

export const AdminMenu = (): React.JSX.Element => {
  const location = useLocation();

  const isOpenAPIEnabled = useAppSelector(state => state.applicationProfile.isOpenAPIEnabled);

  const items = [...adminItems];
  if (isOpenAPIEnabled) items.push(openAPIItem);

  adminNode.items = items.map(item => ({ ...item, parent: adminNode.id }));

  const selectedNode = resolveNodeFromPathname(location.pathname, adminNode.items, 'full');

  markSelection(
    [adminNode, ...(adminNode.items || [])],
    [selectedNode?.id, selectedNode?.parent].filter((id): id is string | number => id !== undefined),
  );

  return <MenuItem node={adminNode} menuColors />;
};

export default AdminMenu;
