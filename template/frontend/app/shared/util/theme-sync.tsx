import { useEffect, useRef } from 'react';
import { useColorScheme } from '@mui/material/styles';

export const ThemeSync = () => {
  const { mode, systemMode, setMode } = useColorScheme();
  const activeMode = (mode === 'system' ? systemMode : mode) || 'light';
  const activeModeRef = useRef(activeMode);
  activeModeRef.current = activeMode;

  useEffect(() => {
    document.documentElement.dataset.bsTheme = activeMode;
    if (activeMode === 'dark') document.documentElement.classList.add('dark-mode');
    else document.documentElement.classList.remove('dark-mode');
  }, [activeMode]);

  useEffect(() => {
    const observer = new MutationObserver(() => {
      const isDark = document.documentElement.classList.contains('dark-mode');
      // only an external change diverges from the active mode; reacting to our own would turn "system" into dark/light
      if (isDark !== (activeModeRef.current === 'dark')) setMode(isDark ? 'dark' : 'light');
    });
    observer.observe(document.documentElement, { attributes: true, attributeFilter: ['class'] });
    return () => observer.disconnect();
  }, [setMode]);

  return <></>;
};
