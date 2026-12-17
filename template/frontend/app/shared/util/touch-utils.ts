import { useEffect, useState } from 'react';

export function useTouch() {
  const [touch, setTouch] = useState(false);

  useEffect(() => {
    const mediaQuery = globalThis.matchMedia('(pointer: coarse)');

    const updateTouchStatus = () => {
      setTouch(mediaQuery.matches);
    };

    updateTouchStatus();

    mediaQuery.addEventListener?.('change', updateTouchStatus);

    return () => {
      mediaQuery.removeEventListener?.('change', updateTouchStatus);
    };
  }, []);

  return touch;
}
