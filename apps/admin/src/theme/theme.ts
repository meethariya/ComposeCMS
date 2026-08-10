import { createTheme, PaletteMode } from '@mui/material/styles';

const accent = {
  50: '#e6f0fa',
  100: '#cce0f5',
  200: '#99c2eb',
  300: '#66a3e0',
  400: '#3385d6',
  500: '#004c99',
  600: '#004080',
  700: '#003366',
  800: '#00264d',
  900: '#001a33',
};

export const createAppTheme = (mode: PaletteMode) => {
  const isDark = mode === 'dark';

  return createTheme({
    palette: {
      mode,

      primary: {
        main: isDark ? accent[400] : accent[500],
        light: accent[300],
        dark: accent[700],
        contrastText: '#ffffff',
      },

      background: {
        default: isDark ? '#0f1214' : '#ffffff',
        paper: isDark ? '#171b1f' : '#ffffff',
      },

      text: {
        primary: isDark ? '#ffffff' : '#0f1214',
        secondary: isDark ? '#a8b0b8' : '#5f666d',
      },

      divider: isDark ? '#2a3036' : '#e2e5e8',
    },

    typography: {
      fontFamily: 'var(--font-inter), sans-serif',
    },

    shape: {
      borderRadius: 8,
    },

    components: {
      MuiButton: {
        defaultProps: {
          disableElevation: true,
        },
      },

      MuiTextField: {
        defaultProps: {
          size: 'small',
        },
      },
    },
    cssVariables: true,
  });
};
