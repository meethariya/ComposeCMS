'use client';

import { ThemeContext } from '@/contexts/themeContext';
import { createAppTheme } from '@/theme/theme';
import { PaletteMode } from '@mui/material';
import { ThemeProvider as MuiThemeProvider } from '@mui/material/styles';
import { useEffect, useMemo, useState } from 'react';

export default function ThemeProvider({ children }: { children: React.ReactNode }) {
  const [mode, setMode] = useState<PaletteMode>('dark');

  useEffect(() => {
    const storedMode = window.localStorage.getItem('themeMode');
    if (storedMode === 'light' || storedMode === 'dark') {
      queueMicrotask(() => setMode(storedMode));
    }
  }, []);

  const toggleTheme = () => {
    setMode((current) => {
      const nextMode = current === 'light' ? 'dark' : 'light';
      if (typeof window !== 'undefined') {
        window.localStorage.setItem('themeMode', nextMode);
      }
      return nextMode;
    });
  };

  const theme = useMemo(() => createAppTheme(mode), [mode]);

  const contextValue = useMemo(
    () => ({
      mode,
      toggleTheme,
    }),
    [mode]
  );

  return (
    <ThemeContext.Provider value={contextValue}>
      <MuiThemeProvider theme={theme}>{children}</MuiThemeProvider>
    </ThemeContext.Provider>
  );
}
