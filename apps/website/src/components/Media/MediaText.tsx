import { ComponentProps } from '@/types/componentProps';
import { JSX } from 'react';

export default function MediaText(props: ComponentProps): JSX.Element {
  return <code>{JSON.stringify(props, undefined, 4)}</code>;
}
