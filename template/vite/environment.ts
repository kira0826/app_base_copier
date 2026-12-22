import { readFileSync } from 'node:fs';

const { config } = JSON.parse(readFileSync(new URL('../package.json', import.meta.url), 'utf-8'));

export default {
  // APP_VERSION can be set in the environment of the build (for example by the CI pipeline).
  VERSION: process.env.APP_VERSION || 'DEV',
  // The Django context path (config.project.APP_PATH), also in package.json; APP_PATH in the environment overrides it.
  PATH: process.env.APP_PATH || config.context_path,
  // The root URL for API calls, ending with a '/' - for example: `"https://api.example.org/myservice/"`.
  // If this URL is left empty (""), then it will be relative to the current context.
  // A separate API server would need CORS enabled on the Django side.
  SERVER_API_URL: '',
};
