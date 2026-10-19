import { PresentationPlaceholder } from '@composecms/sdk/types';

export type ComponentProps = {
  id: string;
  params: unknown;
  placeholders: PresentationPlaceholder[];
};
