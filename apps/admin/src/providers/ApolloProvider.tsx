'use client';

import { ApolloProvider as ApolloProviderBase } from '@apollo/client/react';

import { apolloClient } from '@/utils/ApolloClient';

interface ApolloProviderProps {
  children: React.ReactNode;
}

export default function ApolloProvider({ children }: ApolloProviderProps) {
  return <ApolloProviderBase client={apolloClient}>{children}</ApolloProviderBase>;
}
