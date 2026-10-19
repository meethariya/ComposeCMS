import { JSX } from 'react';

export default function NotFound({ name }: { name: string }): JSX.Element {
  return (
    <article
      style={{
        border: '1px solid red',
        borderRadius: '8px',
        backgroundColor: '#e69a9ab5',
        display: 'flex',
        justifyContent: 'center',
        alignItems: 'center',
        padding: '1rem',
        margin: '0',
      }}
    >
      <h6>{name} not found. Kindly register your component.</h6>
    </article>
  );
}
