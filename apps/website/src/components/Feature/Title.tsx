import type { ComponentProps } from '@composecms/sdk/types';
import type { ReactElement } from 'react';

type HeadingLevel = 'h1' | 'h2' | 'h3' | 'h4' | 'h5' | 'h6';

type TitleFields = {
  text: string;
  level: HeadingLevel;
};

type TitleProps = ComponentProps<TitleFields>;

const HEADING_LEVELS: HeadingLevel[] = ['h1', 'h2', 'h3', 'h4', 'h5', 'h6'];

function isHeadingLevel(value: unknown): value is HeadingLevel {
  return typeof value === 'string' && HEADING_LEVELS.includes(value as HeadingLevel);
}

export default function Title({ fields }: TitleProps): ReactElement | null {
  const { text, level } = fields;

  if (typeof text !== 'string' || !text.trim()) {
    return null;
  }

  const Heading = isHeadingLevel(level) ? level : 'h2';

  return <Heading>{text}</Heading>;
}
