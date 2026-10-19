import {
  Presentation,
  PresentationPlaceholder,
  PresentationPlacement,
  RenderingRegistry,
} from '@/types';
import { JSX } from 'react';

export type PlaceholderProps = {
  phKey: string;
  registry: RenderingRegistry;
  presentation?: Presentation;
  placements?: PresentationPlacement[];
};

function findPlaceholder(
  placeholders: PresentationPlaceholder[],
  key: string
): PresentationPlaceholder | undefined {
  for (const placeholder of placeholders) {
    if (placeholder.key === key) {
      return placeholder;
    }

    for (const placement of placeholder.placements) {
      if (placement.placeholders.length === 0) continue;

      const found = findPlaceholder(placement.placeholders, key);

      if (found) {
        return found;
      }
    }
  }

  return undefined;
}

export function Placeholder({
  phKey,
  presentation,
  registry,
  placements,
}: PlaceholderProps): JSX.Element {
  let presentationPlacements: PresentationPlacement[] = placements ?? [];

  if (!placements) {
    if (!presentation)
      throw Error('Provide either placements or presentation to render placeholder.');

    const placeholder = findPlaceholder(presentation.placeholders, phKey);
    if (!placeholder) return <></>;

    presentationPlacements = placeholder.placements;
  }

  return (
    <>
      {presentationPlacements.map((placement) => {
        console.log(placement.rendering.componentName);
        const UserComponent = registry[placement.rendering.componentName];
        const props = {
          id: placement.id,
          params: placement.params,
          fields: placement.datasource?.groups,
          placeholders: placement.placeholders,
        };

        if (!UserComponent) return <h6>Component not registered</h6>;

        return <UserComponent key={placement.id} {...props} />;
      })}
    </>
  );
}
