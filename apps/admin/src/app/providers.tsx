'use client';

import { AppRouterCacheProvider } from '@mui/material-nextjs/v16-appRouter';

import ApolloProvider from '@/providers/ApolloProvider';
import ComposeSnackbarProvider from '@/providers/SnackbarProvider';
import ThemeProvider from '@/providers/ThemeProvider';

interface ProvidersProps {
  children: React.ReactNode;
}

export default function Providers({ children }: ProvidersProps) {
  return (
    <AppRouterCacheProvider>
      <ThemeProvider>
        <ComposeSnackbarProvider>
          <ApolloProvider>{children}</ApolloProvider>
        </ComposeSnackbarProvider>
      </ThemeProvider>
    </AppRouterCacheProvider>
  );
}
