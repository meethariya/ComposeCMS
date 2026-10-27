'use client';

import { ComposeCMSProvider } from '@composecms/sdk';
import { Page } from '@composecms/sdk/types';

export default function Providers({ children, page }: { children: React.ReactNode; page: Page }) {
  return <ComposeCMSProvider page={page}>{children}</ComposeCMSProvider>;
}
