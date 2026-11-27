import type { ComponentProps } from '@composecms/sdk/types';
import type { ReactElement } from 'react';

type RichTextFields = {
  text: string;
};

type RichTextProps = ComponentProps<RichTextFields>;

export default function RichText({ fields }: RichTextProps): ReactElement | null {
  const { text } = fields;

  if (typeof text !== 'string' || !text.trim()) {
    return null;
  }

  return <div className="rich-text" dangerouslySetInnerHTML={{ __html: text }} />;
}
