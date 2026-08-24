'use client';

import { useEffect, useRef } from 'react';

type UseSaveShortcutOptions = {
  enabled?: boolean;
};

export default function useSaveShortcut(
  callback: () => void | Promise<void>,
  options: UseSaveShortcutOptions = {}
) {
  const { enabled = true } = options;

  const callbackRef = useRef(callback);

  useEffect(() => {
    callbackRef.current = callback;
  }, [callback]);

  useEffect(() => {
    if (!enabled) return;

    const handleKeyDown = (event: KeyboardEvent) => {
      if (event.repeat) return;
      const isSaveShortcut = (event.ctrlKey || event.metaKey) && event.key.toLowerCase() === 's';

      if (!isSaveShortcut) return;

      event.preventDefault();
      void callbackRef.current();
    };

    window.addEventListener('keydown', handleKeyDown);

    return () => {
      window.removeEventListener('keydown', handleKeyDown);
    };
  }, [enabled]);
}
