import { UUID } from 'crypto';
import type ItemField from './ItemField';
import type Template from './Template';

type Item = {
  id: UUID;
  name: string;
  displayName: string;
  description: string | null;
  path: string;
  sortOrder: number;
  templateId: UUID;
  template: Template;
  parent: Item | null;
  createdAt: Date;
  updatedAt: Date;
  fields: ItemField[];
  children: Item[];
};

export default Item;
