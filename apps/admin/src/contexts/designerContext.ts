'use client';

import { SelectOption } from '@/components/Forms/Fields/Select/SelectField';
import { createContext, useContext } from 'react';

type DesignerContextValue = {
  options: SelectOption[];
};

export const DesignerContext = createContext<DesignerContextValue | undefined>(undefined);

export function useDesignerContext() {
  const context = useContext(DesignerContext);

  if (!context) throw new Error('useDesignerContext must be used within DesignerProvider');

  return context;
}
