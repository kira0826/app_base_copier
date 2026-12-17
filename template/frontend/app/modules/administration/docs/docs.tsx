import axios from 'axios';
import { useEffect, useRef } from 'react';
import { SwaggerUIBundle, SwaggerUIStandalonePreset } from 'swagger-ui-dist';
import 'swagger-ui-dist/swagger-ui.css';

const AlwaysEnableTryItOutPlugin = function () {
  return {
    components: {
      TryItOutButton: () => null,
    },
  };
};

function getCSRF() {
  const name = 'XSRF-TOKEN=';
  const ca = document.cookie.split(';');
  for (const item of ca) {
    const trimmed = item.trimStart();
    if (trimmed.includes(name)) return trimmed.substring(name.length);
  }
  return '';
}

function sortUrls(urls) {
  if (!urls) return urls;

  urls.sort((a, b) => compareUrls(a.name.toLowerCase(), b.name.toLowerCase()));

  return urls;
}

function compareUrls(nameA, nameB) {
  if (nameA.includes('(default)')) return -1;
  if (nameB.includes('(default)')) return 1;
  if (nameA.includes('(management)')) return -1;
  if (nameB.includes('(management)')) return 1;
  return nameA.localeCompare(nameB);
}

const DocsPage = () => {
  const containerRef = useRef(null);

  useEffect(() => {
    const originalPushState = globalThis.history.pushState;

    globalThis.history.pushState = function (state, title, url) {
      if (state === null && title === null && url?.toString().startsWith('#/')) {
        const currentPath = globalThis.location.pathname;
        const cleanPath = currentPath.endsWith('/') ? currentPath : `${currentPath}/`;
        url = cleanPath + url;
      }
      return originalPushState.apply(this, [state, title, url]);
    };

    return () => {
      globalThis.history.pushState = originalPushState;
    };
  }, []);

  useEffect(() => {
    if (containerRef.current) {
      axios
        .get('management/jhiopenapigroups')
        .then(response => {
          SwaggerUIBundle({
            urls: sortUrls(response.data.map(group => ({ name: group.description, url: 'v3/api-docs/' + group.group }))),
            domNode: containerRef.current,
            deepLinking: true,
            filter: true,
            tryItOutEnabled: true,
            presets: [SwaggerUIBundle.presets.apis, SwaggerUIStandalonePreset],
            plugins: [AlwaysEnableTryItOutPlugin],
            layout: 'StandaloneLayout',
            requestInterceptor(request) {
              request.headers['X-XSRF-TOKEN'] = getCSRF();
              return request;
            },
            withCredentials: true,
            onComplete() {
              const currentHash = globalThis.location.hash;
              if (currentHash) {
                const id = currentHash.replace('#/', '').replaceAll('/', '-');
                const element = document.getElementById(`operations-${id}`);
                if (element) element.scrollIntoView({ behavior: 'smooth', block: 'center' });
              }
            },
          });
        })
        .catch(error => {
          console.error('Failed to fetch default API docs', error);
        });
    }
  }, []);

  return <div ref={containerRef} />;
};

export default DocsPage;
