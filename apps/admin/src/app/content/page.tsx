'use client';

import DarkModeIcon from '@mui/icons-material/DarkMode';
import LightModeIcon from '@mui/icons-material/LightMode';
import { IconButton, Stack, Typography } from '@mui/material';

import { useAppTheme } from '@/contexts/themeContext';

export default function Home() {
  const { mode, toggleTheme } = useAppTheme();

  return (
    <Stack spacing={2}>
      <Typography variant="h1" component="h1">
        Content editor page
      </Typography>

      <IconButton
        onClick={toggleTheme}
        sx={{
          width: 'min-content',
        }}
      >
        {mode === 'light' ? <DarkModeIcon /> : <LightModeIcon />}
      </IconButton>
    </Stack>
  );
}
