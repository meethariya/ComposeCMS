import { renderingRegistry } from '@/composecms/renderingRegistry';
import { ComponentProps } from '@/types/componentProps';
import { Placeholder } from '@composecms/sdk/components';
import { JSX } from 'react';

type HeroBannerProps = ComponentProps & {
  fields: {
    content: {
      title: string;
    };
  };
};

export default function HeroBanner(props: HeroBannerProps): JSX.Element {
  return (
    <section>
      <pre>
        <code>{JSON.stringify(props, undefined, 4)}</code>
      </pre>
      <hr></hr>
      <ul>
        {props.placeholders.map((placeholder) => {
          return (
            <li key={placeholder.id}>
              <Placeholder
                phKey={placeholder.key}
                registry={renderingRegistry}
                placements={placeholder.placements}
              />
            </li>
          );
        })}
      </ul>
    </section>
  );
}
