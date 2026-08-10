'use client';

import { AppRouterCacheProvider } from '@mui/material-nextjs/v16-appRouter';

import ApolloProvider from '@/providers/ApolloProvider';
import ThemeProvider from '@/providers/ThemeProvider';

interface ProvidersProps {
  children: React.ReactNode;
}

export default function Providers({ children }: ProvidersProps) {
  return (
    <AppRouterCacheProvider>
      <ThemeProvider>
        <ApolloProvider>{children}</ApolloProvider>
      </ThemeProvider>
    </AppRouterCacheProvider>
  );
}
