import { ComponentProps, PagePlaceholder, RenderingRegistry } from '@/types';
import { mapItemFields } from '@/utils/util';
import { JSX } from 'react';
import NotFound from '../NotFound/NotFound';

export type PlaceholderProps = {
  placeholder: PagePlaceholder;
  registry: RenderingRegistry;
};

export function Placeholder({ placeholder, registry }: PlaceholderProps): JSX.Element {
  return (
    <>
      {placeholder.components.map((component, index) => {
        const UserComponent = registry[component.name];
        console.log({ component });
        const props: ComponentProps = {
          id: component.id,
          params: component.params,
          fields: mapItemFields(component.datasource?.fields ?? []),
          placeholders: component.placeholders,
        };

        if (!UserComponent)
          return <NotFound key={`not-found-${placeholder.key}-${index}`} name={component.name} />;

        return <UserComponent key={component.id} {...props} />;
      })}
    </>
  );
}
