import { ItemField, PagePlaceholder } from '@/types/__generated__/graphql';

export type ComponentProps = {
  id: string;
  params: unknown;
  placeholders: PagePlaceholder[];
  fields: ItemField[];
};
