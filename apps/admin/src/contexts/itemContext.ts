'use client';

import { GetItemByIdQuery } from '@/graphql/queries/items.generated';
import { ErrorLike } from '@apollo/client';
import { createContext, Dispatch, SetStateAction, useContext } from 'react';

type ItemContextValue = {
  item: GetItemByIdQuery['item'] | undefined;
  setItem: Dispatch<SetStateAction<GetItemByIdQuery['item'] | undefined>>;
  loading: boolean;
  setLoading: Dispatch<SetStateAction<boolean>>;
  error: ErrorLike | undefined;
  setError: Dispatch<SetStateAction<ErrorLike | undefined>>;
};

export const ItemContext = createContext<ItemContextValue | undefined>(undefined);

export function useItemContext() {
  const context = useContext(ItemContext);

  if (!context) throw new Error('useItemContext must be used within ItemProvider');

  return context;
}
