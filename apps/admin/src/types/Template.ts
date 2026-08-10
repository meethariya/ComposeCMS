import { UUID } from 'crypto';
import type TemplateField from './TemplateField';

type Template = {
  id: UUID;
  name: string;
  displayName: string;
  description: string | null;
  fields: TemplateField[];
  allFields: TemplateField[];
  baseTemplates: Template[];
};

export default Template;
