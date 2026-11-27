import { ItemField } from '@/types/__generated__/graphql';
import path from 'node:path';

export const COMPONENTS_DIR = path.join(process.cwd(), 'src', 'components');

export function mapItemFields(fields: ItemField[]): Record<string, unknown> {
  return Object.fromEntries(fields.map(({ name, value }) => [name, value]));
}
