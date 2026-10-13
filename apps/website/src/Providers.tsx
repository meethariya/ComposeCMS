'use client';

import { ComposeCMSProvider } from '@composecms/sdk';
import { Presentation } from '@composecms/sdk/types';

export default function Providers({
  children,
  presentation,
}: {
  children: React.ReactNode;
  presentation: Presentation;
}) {
  return <ComposeCMSProvider page={presentation}>{children}</ComposeCMSProvider>;
}
