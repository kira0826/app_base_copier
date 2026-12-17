import { collectEntityReducers, type EntityModule } from './registry';

// Every entity generated under app/entities/<kebab>/index.ts registers its reducer here (no needles).
const entitiesReducers = collectEntityReducers(import.meta.glob<EntityModule>('./*/index.ts', { eager: true }));

export default entitiesReducers;
