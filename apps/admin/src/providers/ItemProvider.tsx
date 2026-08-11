'use client';

import { ItemContext } from '@/contexts/itemContext';
import { GetItemByIdQuery } from '@/graphql/queries/items.generated';
import { ErrorLike } from '@apollo/client';
import { useState } from 'react';

interface ItemProps {
  children: React.ReactNode;
}

export default function ItemProvider({ children }: ItemProps) {
  const [item, setItem] = useState<GetItemByIdQuery['item'] | undefined>(undefined);
  const [loading, setLoading] = useState<boolean>(false);
  const [error, setError] = useState<ErrorLike | undefined>(undefined);

  return (
    <ItemContext.Provider
      value={{
        item,
        setItem,
        loading,
        setLoading,
        error,
        setError,
      }}
    >
      {children}
    </ItemContext.Provider>
  );
}
