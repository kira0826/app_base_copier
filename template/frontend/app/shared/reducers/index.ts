import { loadingBarReducer as loadingBar } from 'react-redux-loading-bar';

import administration from 'app/modules/administration/administration.reducer';
import menu from 'app/shared/layout/menus/menu.reducer';
import entitiesReducers from 'app/entities/reducers';
import locale from './locale';
import authentication from './authentication';

const rootReducer = {
  authentication,
  locale,
  administration,
  loadingBar,
  menu,
  ...entitiesReducers,
};

export default rootReducer;
