import { Plugin } from 'vite';
import environment from '../environment.ts';

export default function htmlBasePlugin(): Plugin {
  return {
    name: 'html-base-plugin',
    transformIndexHtml(html) {
      return html.replace(/<head>/, `<head>\n  <base href="${environment.PATH}/" />`);
    },
  };
}
