import { JSX } from 'react';
import MenuItem from 'app/shared/layout/menus/menu-item';
import { INode } from 'app/shared/util/menu-utils';
import { DarkModeIcon, DesktopWindowsIcon, LightModeIcon, RoutineIcon } from 'app/shared/util/icons-loader';
import { useColorScheme } from '@mui/material/styles';

type IThemeItem = INode & { value: 'system' | 'light' | 'dark' };

const themeItems: IThemeItem[] = [
  {
    id: 2,
    value: 'system',
    translateKey: 'global.menu.themes.system',
    Icon: DesktopWindowsIcon,
  },
  {
    id: 3,
    value: 'light',
    translateKey: 'global.menu.themes.light',
    Icon: LightModeIcon,
  },
  {
    id: 4,
    value: 'dark',
    translateKey: 'global.menu.themes.dark',
    Icon: DarkModeIcon,
  },
];

const themeNode: { items?: IThemeItem[] } & INode = {
  id: 1,
  translateKey: 'global.menu.theme',
  Icon: RoutineIcon,
  items: themeItems,
};

export const ThemeMenu = (): JSX.Element => {
  const { mode, setMode } = useColorScheme();

  themeNode.items?.forEach(item => {
    item.onClick = () => setMode(item.value);
    item.isSelected = item.value === mode;
  });

  return <MenuItem node={themeNode} menuColors />;
};

export default ThemeMenu;
