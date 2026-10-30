import { createTheme, PaletteMode } from '@mui/material/styles';
declare module '@mui/material/styles' {
  interface Palette {
    accent: {
      50: string;
      100: string;
      200: string;
      300: string;
      400: string;
      500: string;
      600: string;
      700: string;
      800: string;
      900: string;
    };
  }
  interface PaletteOptions {
    accent?: {
      50?: string;
      100?: string;
      200?: string;
      300?: string;
      400?: string;
      500?: string;
      600?: string;
      700?: string;
      800?: string;
      900?: string;
    };
  }
}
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
      accent,

      primary: {
        main: isDark ? accent[400] : accent[500],
        light: accent[300],
        dark: accent[700],
        contrastText: '#ffffff',
      },

      background: {
        default: isDark ? '#0f1214' : '#f5f6f8',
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

      fontSize: 14,

      h1: {
        fontSize: '1.5rem', // 24px
        fontWeight: 600,
      },

      h2: {
        fontSize: '1.375rem', // 22px
        fontWeight: 600,
      },

      h3: {
        fontSize: '1.25rem', // 20px
        fontWeight: 600,
      },

      h4: {
        fontSize: '1.125rem', // 18px
        fontWeight: 600,
      },

      h5: {
        fontSize: '1rem', // 16px
        fontWeight: 600,
      },

      h6: {
        fontSize: '0.9375rem', // 15px
        fontWeight: 600,
      },

      body1: {
        fontSize: '0.875rem', // 14px
      },

      body2: {
        fontSize: '0.8125rem', // 13px
      },

      subtitle1: {
        fontSize: '0.875rem', // 14px
        fontWeight: 500,
      },

      subtitle2: {
        fontSize: '0.8125rem', // 13px
        fontWeight: 500,
      },

      caption: {
        fontSize: '0.75rem', // 12px
      },

      button: {
        fontSize: '0.8125rem', // 13px
        fontWeight: 500,
        textTransform: 'none',
      },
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
      MuiSnackbarContent: {
        styleOverrides: {
          root: {
            maxWidth: 500,
            width: 'calc(100vw - 32px)',
          },
          message: {
            minWidth: 0,
          },
        },
      },
    },
    cssVariables: true,
  });
};
