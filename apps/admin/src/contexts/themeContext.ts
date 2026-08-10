'use client';

import { PaletteMode } from '@mui/material';
import { createContext, useContext } from 'react';

type ThemeContextValue = {
  mode: PaletteMode;
  toggleTheme: () => void;
};

export const ThemeContext = createContext<ThemeContextValue | undefined>(undefined);

export function useAppTheme() {
  const context = useContext(ThemeContext);

  if (!context) {
    throw new Error('useAppTheme must be used within ThemeProviderWrapper');
  }

  return context;
}
