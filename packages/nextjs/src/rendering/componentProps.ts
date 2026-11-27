import { PagePlaceholder } from '@/types/__generated__/graphql';

export type ComponentProps<TFields extends Record<string, unknown> = Record<string, unknown>> = {
  id: string;
  params: unknown;
  placeholders: PagePlaceholder[];
  fields: TFields;
};
