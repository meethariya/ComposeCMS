'use client';

import dynamic from 'next/dynamic';

const RichText = dynamic(() => import('@/utils/CustomRichTextEditor'), {
  ssr: false,
});

export default RichText;
