import fs from 'fs';
import path from 'path';

import tsconfig from '../tsconfig.app.json' with { type: 'json' };

const _root = path.resolve(import.meta.dirname, '..');

function root(args) {
  args = Array.prototype.slice.call(arguments, 0);
  return path.join.apply(path, [_root].concat(args));
}

function mapTypescriptAliasToViteAlias(alias = {}) {
  const viteAliases = { ...alias };
  if (!tsconfig.compilerOptions.paths) {
    return viteAliases;
  }
  Object.entries(tsconfig.compilerOptions.paths)
    .filter(([_key, value]) => {
      // use Typescript alias in vite only if this has value
      return !!value.length;
    })
    .map(([key, value]) => {
      // if Typescript alias ends with /* then remove this for vite
      const regexToReplace = /\/\*$/;
      const aliasKey = key.replace(regexToReplace, '');
      const aliasValue = value[0].replace(regexToReplace, '');
      return [aliasKey, root(aliasValue)];
    })
    .reduce((aliases, [key, value]) => {
      aliases[key] = value;
      return aliases;
    }, viteAliases);
  return viteAliases;
}

function deepMerge(target, source) {
  for (const key in source) {
    if (source[key] && typeof source[key] === 'object' && !Array.isArray(source[key])) {
      if (!target[key]) target[key] = {};
      deepMerge(target[key], source[key]);
    } else {
      target[key] = source[key];
    }
  }
  return target;
}

function mergeI18nJson() {
  const srcBase = root('frontend/i18n');
  const destBase = root('frontend/public/i18n');

  if (!fs.existsSync(destBase)) {
    fs.mkdirSync(destBase, { recursive: true });
  }

  const locales = ['es', 'en'];

  locales.forEach(locale => {
    const localeDir = path.join(srcBase, locale);
    if (!fs.existsSync(localeDir)) return;

    const files = fs
      .readdirSync(localeDir)
      .filter(file => file.endsWith('.json'))
      .map(file => path.join(localeDir, file));

    const merged = files.reduce((acc, file) => {
      let content;
      try {
        content = JSON.parse(fs.readFileSync(file, 'utf-8'));
      } catch {
        content = {};
      }
      return deepMerge(acc, content);
    }, {});

    const destFile = path.join(destBase, `${locale}.json`);
    fs.writeFileSync(destFile, JSON.stringify(merged, null, 2));
  });
}

export default {
  root,
  mapTypescriptAliasToViteAlias,
  mergeI18nJson,
};
