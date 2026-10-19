import { PresentationPlaceholder, RenderingRegistry } from '@/types';
import { JSX } from 'react';
import NotFound from '../NotFound/NotFound';

export type PlaceholderProps = {
  placeholder: PresentationPlaceholder;
  registry: RenderingRegistry;
};

export function Placeholder({ placeholder, registry }: PlaceholderProps): JSX.Element {
  return (
    <>
      {placeholder.placements.map((placement) => {
        const UserComponent = registry[placement.rendering.componentName];
        const props = {
          id: placement.id,
          params: placement.params,
          fields: placement.datasource?.groups,
          placeholders: placement.placeholders,
          groups: placement.datasource?.groups ?? [],
        };

        if (!UserComponent) return <NotFound name={placement.rendering.componentName} />;

        return <UserComponent key={placement.id} {...props} />;
      })}
    </>
  );
}
