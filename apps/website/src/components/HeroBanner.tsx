import { renderingRegistry } from '@/composecms/renderingRegistry';
import { Placeholder } from '@composecms/sdk/components';
import type { ComponentProps } from '@composecms/sdk/types';
import { JSX } from 'react';

export default function HeroBanner(props: ComponentProps): JSX.Element {
  return (
    <section style={{ border: '1px solid black', padding: '1rem' }}>
      <pre>
        <code>{JSON.stringify(props, undefined, 4)}</code>
      </pre>
      <hr></hr>
      <ul>
        {props.placeholders.map((placeholder) => {
          return (
            <li key={placeholder.key}>
              <Placeholder placeholder={placeholder} registry={renderingRegistry} />
            </li>
          );
        })}
      </ul>
    </section>
  );
}
