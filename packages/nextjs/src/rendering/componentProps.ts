import { PresentationGroup, PresentationPlaceholder } from '@/types/__generated__/graphql';

export type ComponentProps = {
  id: string;
  params: unknown;
  placeholders: PresentationPlaceholder[];
  groups: PresentationGroup[];
};
