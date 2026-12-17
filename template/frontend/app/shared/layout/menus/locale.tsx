import MenuItem from 'app/shared/layout/menus/menu-item';
import { useAppDispatch, useAppSelector } from 'app/config/store';
import { INode } from 'app/shared/util/menu-utils';
import { TranslateIcon } from 'app/shared/util/icons-loader';
import { setLocale } from 'app/shared/reducers/locale';
import { Storage } from 'app/shared/util/storage';

type ILocaleItem = INode & { langKey: string };

const localeItems: ILocaleItem[] = [
  {
    id: 2,
    langKey: 'es',
    translateKey: 'global.menu.languages.es',
  },
  {
    id: 3,
    langKey: 'en',
    translateKey: 'global.menu.languages.en',
  },
];

const localeNode: { items?: ILocaleItem[] } & INode = {
  id: 1,
  translateKey: 'global.menu.language',
  Icon: TranslateIcon,
  items: localeItems,
};

export const LocaleMenu = (): React.JSX.Element => {
  const dispatch = useAppDispatch();

  const currentLocale = useAppSelector(state => state.locale.currentLocale);

  localeNode.items?.forEach(item => {
    item.onClick = () => {
      Storage.session.set('locale', item.langKey);
      dispatch(setLocale(item.langKey));
    };
    item.isSelected = item.langKey === currentLocale;
  });

  return <MenuItem node={localeNode} menuColors />;
};

export default LocaleMenu;
