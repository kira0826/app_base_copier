import { setDefaultLocale } from 'app/shared/i18n';
import { Storage } from 'app/shared/util/storage';

import { setLocale } from 'app/shared/reducers/locale';

setDefaultLocale('es');

export const languages: any = {
  es: { name: 'Español' },
  en: { name: 'English' },
  // jhipster-needle-i18n-language-key-pipe - JHipster will add/remove languages in this object
};

export const locales = Object.keys(languages).sort((a, b) => a.localeCompare(b));

export const registerLocale = store => {
  store.dispatch(setLocale(Storage.session.get('locale', 'es')));
};
