import { defineConfig, loadEnv, type UserConfig } from 'vite';
import react from '@vitejs/plugin-react';
import checker from 'vite-plugin-checker';
import { hashElement } from 'folder-hash';
import utils from './utils.ts';
import environment from './environment.ts';
import htmlBasePlugin from './plugins/html-base-plugin.ts';
import watchI18nPlugin from './plugins/watch-i18-plugin.ts';
import { viteStaticCopy } from 'vite-plugin-static-copy';
import basicSsl from '@vitejs/plugin-basic-ssl';

utils.mergeI18nJson();

export default defineConfig(async ({ mode }): Promise<UserConfig> => {
  const env = loadEnv(mode, process.cwd(), '') as Record<string, string>;

  const ssl = env.SSL === 'true';

  const development = mode === 'development';

  const languagesHash = await hashElement(utils.root('frontend/i18n'), {
    algo: 'md5',
    encoding: 'hex',
    files: { include: ['*.json'] },
  });

  return {
    appType: 'spa',
    root: utils.root('frontend'),
    base: environment.PATH,
    build: {
      outDir: utils.root('build/static/'),
      emptyOutDir: true,
      sourcemap: development,
      rollupOptions: {
        output: {
          entryFileNames: development ? '[name].js' : '[name].[hash].js',
          chunkFileNames: development ? '[name].js' : '[name].[hash].js',
          assetFileNames: development ? '[name].[ext]' : '[name].[hash].[ext]',
        },
      },
    },
    server: {
      port: 9000,
      proxy: Object.fromEntries(
        ['api', 'services', 'management', 'v3/api-docs', 'h2-console', 'auth', 'oauth2', 'login'].map(proxyPath => [
          `${environment.PATH}/${proxyPath}`,
          {
            target: `http${ssl ? 's' : ''}://localhost:${process.env.npm_package_config_backend_port ?? 8080}`,
            secure: development ? false : true,
          },
        ]),
      ),
    },
    css: {
      preprocessorOptions: {
        scss: {
          quietDeps: true,
          silenceDeprecations: ['import'],
        },
      },
    },
    define: {
      'process.env.LOG_LEVEL': JSON.stringify(development ? 'info' : 'error'),
      I18N_HASH: JSON.stringify(languagesHash.hash),
      DEVELOPMENT: JSON.stringify(development),
      VERSION: JSON.stringify(environment.VERSION),
      SERVER_API_URL: JSON.stringify(environment.SERVER_API_URL),
    },
    resolve: {
      alias: {
        path: 'path-browserify',
        ...utils.mapTypescriptAliasToViteAlias(),
        ...Object.fromEntries(['fs', 'url', 'source-map-js'].map(m => [m, utils.root('vite/shims/empty.ts')])),
      },
    },
    plugins: [
      react(),
      checker({
        typescript: {
          buildMode: true,
        },
        eslint: {
          lintCommand: 'eslint "./**/*.{ts,tsx}"',
        },
      }),
      htmlBasePlugin(),
      watchI18nPlugin(),
      viteStaticCopy({
        targets: [
          {
            src: 'content/',
            dest: '',
          },
          {
            src: 'favicon.ico',
            dest: '',
          },
          {
            src: 'manifest.webapp',
            dest: '',
          },
          {
            src: 'robots.txt',
            dest: '',
          },
        ],
      }),

      ...(ssl ? [basicSsl()] : []),
    ],
  };
});
