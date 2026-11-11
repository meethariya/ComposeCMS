import type { ComponentProps } from '@composecms/sdk/types';
import { JSX } from 'react';

export default function List(props: ComponentProps): JSX.Element {
  const needsBullet = props.fields.some(
    (field) => field.name === 'needs_bullet' && field.value === true
  );
  const color = props.fields.find((field) => field.name === 'color')?.value || 'black';
  return (
    <ul
      style={{
        border: '1px solid black',
        padding: '1rem',
        listStyleType: needsBullet ? 'disc' : 'none',
      }}
    >
      {props.fields.map((field, index) => {
        return (
          <li key={`field.name-${index}`} style={{ color }}>
            <strong>{field.name}</strong>: {field.value}
          </li>
        );
      })}
    </ul>
  );
}
