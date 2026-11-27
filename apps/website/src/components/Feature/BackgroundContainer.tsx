import { renderingRegistry } from '@/composecms/renderingRegistry';
import { Placeholder } from '@composecms/sdk/components';
import type { ComponentProps } from '@composecms/sdk/types';
import type { ReactElement } from 'react';

type BackgroundContainerFields = {
  'background-color': string;
  padding: number;
};

type BackgroundContainerProps = ComponentProps<BackgroundContainerFields>;

export default function BackgroundContainer({
  id,
  fields,
  placeholders,
}: BackgroundContainerProps): ReactElement {
  const { 'background-color': backgroundColor, padding } = fields;

  const placeholder = placeholders.find((item) => item.key === `background-container##${id}`);

  return (
    <section
      style={{
        backgroundColor: backgroundColor || 'transparent',
        padding: typeof padding === 'number' ? `${padding}px` : undefined,
      }}
    >
      {placeholder && <Placeholder placeholder={placeholder} registry={renderingRegistry} />}
    </section>
  );
}
