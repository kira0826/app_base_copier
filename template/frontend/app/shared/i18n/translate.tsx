import React, { useSyncExternalStore } from 'react';

import { InterpolateParams, getVersion, subscribe, translate } from './translations';

export interface TranslateProps {
  contentKey: string;
  interpolate?: InterpolateParams;
  component?: React.ElementType;
  children?: React.ReactNode;
}

/** Renders the translation of `contentKey` as text (never as HTML) and follows locale changes. */
export const Translate = ({ contentKey, interpolate, component: Component = 'span' }: TranslateProps): React.JSX.Element => {
  useSyncExternalStore(subscribe, getVersion);
  return <Component>{translate(contentKey, interpolate)}</Component>;
};

/** Re-renders the calling component when translations or the locale change. */
export const useTranslationVersion = (): number => useSyncExternalStore(subscribe, getVersion);
