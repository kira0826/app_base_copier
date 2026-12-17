import { loadingBarReducer as loadingBar } from 'react-redux-loading-bar';

import administration from 'app/modules/administration/administration.reducer';
import menu from 'app/shared/layout/menus/menu.reducer';
import entitiesReducers from 'app/entities/reducers';
import locale from './locale';
import authentication from './authentication';
import applicationProfile from './application-profile';

/* jhipster-needle-add-reducer-import - JHipster will add reducer here */

const rootReducer = {
  authentication,
  locale,
  applicationProfile,
  administration,
  loadingBar,
  /* jhipster-needle-add-reducer-combine - JHipster will add reducer here */
  menu,
  ...entitiesReducers,
};

export default rootReducer;
