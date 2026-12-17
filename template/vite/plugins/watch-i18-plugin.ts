import { Plugin } from 'vite';
import chokidar from 'chokidar';
import utils from '../utils.ts';

export default function watchI18nPlugin(): Plugin {
  return {
    name: 'watch-i18n-plugin',
    apply: 'serve',
    configureServer(server) {
      const watcher = chokidar.watch(utils.root('frontend/i18n'), {
        ignoreInitial: true,
      });

      const runMerge = () => {
        utils.mergeI18nJson();
        server.ws.send({ type: 'full-reload' });
      };

      watcher.on('all', runMerge);
    },
  };
}
