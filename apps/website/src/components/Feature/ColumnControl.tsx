import { renderingRegistry } from '@/composecms/renderingRegistry';
import { Placeholder } from '@composecms/sdk/components';
import type { ComponentProps } from '@composecms/sdk/types';
import type { ReactElement } from 'react';

type ColumnControlFields = {
  columns: number;
  'column-gap': number;
};

type ColumnControlProps = ComponentProps<ColumnControlFields>;

const MAX_COLUMNS = 12;

export default function ColumnControl({
  id,
  fields,
  placeholders,
}: ColumnControlProps): ReactElement {
  const columns = Math.min(MAX_COLUMNS, Math.max(1, Math.floor(Number(fields.columns) || 1)));

  const columnGap = Number.isFinite(Number(fields['column-gap']))
    ? Math.max(0, Number(fields['column-gap']))
    : 0;

  return (
    <div
      className="column-control"
      style={{
        display: 'grid',
        gridTemplateColumns: `repeat(${columns}, minmax(0, 1fr))`,
        gap: `${columnGap}px`,
      }}
    >
      {Array.from({ length: columns }, (_, index) => {
        const placeholderKey = `column-control-${index + 1}##${id}`;

        const placeholder = placeholders.find((item) => item.key === placeholderKey);

        return (
          <div className="column-control__column" key={placeholderKey}>
            {placeholder && <Placeholder placeholder={placeholder} registry={renderingRegistry} />}
          </div>
        );
      })}
    </div>
  );
}
