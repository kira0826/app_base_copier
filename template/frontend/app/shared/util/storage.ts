function read<T>(key: string, defaultValue: T): T;
function read<T>(key: string): T | undefined;
function read<T>(key: string, defaultValue?: T): T | undefined {
  const raw = window.sessionStorage.getItem(key);
  if (!raw || raw === 'undefined') return defaultValue;
  try {
    return JSON.parse(raw) as T;
  } catch {
    return raw as T;
  }
}

/** JSON values in sessionStorage; plain strings stored by hand are read back as they are. */
export const Storage = {
  session: {
    get: read,
    set: (key: string, value: unknown): void => window.sessionStorage.setItem(key, JSON.stringify(value)),
    remove: (key: string): void => window.sessionStorage.removeItem(key),
  },
};
