import { UUID } from 'crypto';
import type TemplateField from './TemplateField';

type ItemField = {
  id: UUID;
  itemId: UUID;
  templateFieldId: UUID;
  templateField: TemplateField;
  value: JSON | null;
  createdAt: Date;
  updatedAt: Date;
};

export default ItemField;
