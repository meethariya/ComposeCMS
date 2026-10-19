import { ComponentProps } from '@composecms/sdk/types';
import { JSX } from 'react';

export default function MediaText(props: ComponentProps): JSX.Element {
  return <code>{JSON.stringify(props, undefined, 4)}</code>;
}
