import { PagePlaceholder } from '../types/index';

export type ComponentProps<TFields extends Record<string, unknown> = Record<string, unknown>> = {
  id: string;
  params: unknown;
  placeholders: PagePlaceholder[];
  fields: TFields;
};
