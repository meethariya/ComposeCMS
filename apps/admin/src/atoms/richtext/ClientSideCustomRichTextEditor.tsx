'use client';

import dynamic from 'next/dynamic';

const ClientSideCustomRichTextEditor = dynamic(() => import('@/utils/CustomRichTextEditor'), {
  ssr: false,
});

export default ClientSideCustomRichTextEditor;
