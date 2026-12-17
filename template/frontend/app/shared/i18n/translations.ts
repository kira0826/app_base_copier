import merge from 'lodash/merge';

type Translations = Record<string, unknown>;
export type InterpolateParams = Record<string, string | number | boolean | null | undefined>;

const MISSING = 'translation-not-found';

const state = {
  defaultLocale: '',
  locale: '',
  translations: {} as Record<string, Translations>,
  version: 0,
};
const listeners = new Set<() => void>();

const changed = (): void => {
  state.version += 1;
  listeners.forEach(listener => listener());
};

export const subscribe = (listener: () => void): (() => void) => {
  listeners.add(listener);
  return () => listeners.delete(listener);
};

export const getVersion = (): number => state.version;

export const registerTranslations = (locale: string, translations: Translations): void => {
  state.translations[locale] = merge(state.translations[locale] ?? {}, translations);
  changed();
};

export const hasTranslations = (locale: string): boolean => locale in state.translations;

export const setDefaultLocale = (locale: string): void => {
  state.defaultLocale = locale;
  changed();
};

export const setCurrentLocale = (locale: string): void => {
  state.locale = locale || state.defaultLocale;
  changed();
};

export const getCurrentLocale = (): string => state.locale || state.defaultLocale;

/** Clears every locale; meant for tests. */
export const resetTranslations = (): void => {
  state.translations = {};
  state.locale = '';
  changed();
};

/** Resolves `a.b.c`, also when a JSON key itself contains dots (`"refresh.button"`, `"error.http.403"`). */
const lookup = (node: unknown, parts: string[]): unknown => {
  if (parts.length === 0) return node;
  if (node === null || typeof node !== 'object') return undefined;
  const record = node as Record<string, unknown>;
  for (let size = 1; size <= parts.length; size++) {
    const key = parts.slice(0, size).join('.');
    if (key in record) {
      const found = lookup(record[key], parts.slice(size));
      if (found !== undefined) return found;
    }
  }
  return undefined;
};

const interpolate = (text: string, params?: InterpolateParams): string =>
  params ? text.replace(/{{\s?(\w+)\s?}}/g, (_match, name: string) => (params[name] == null ? '' : String(params[name]))) : text;

/** Text for `contentKey` in the current locale; `translation-not-found[key]` when missing, empty before any file loads. */
export const translate = (contentKey: string, params?: InterpolateParams): string => {
  if (Object.keys(state.translations).length === 0) return '';
  const value = lookup(state.translations[getCurrentLocale()], contentKey.split('.'));
  if (typeof value === 'string') return interpolate(value, params);
  if (typeof value === 'number' || typeof value === 'boolean') return String(value);
  return `${MISSING}[${contentKey}]`;
};
