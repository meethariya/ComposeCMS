import type FieldType from './FieldType';

type TemplateField = {
  id: string;
  fieldType: FieldType;
  name: string;
  displayName: string | null;
  description: string | null;
  source: string | null;
  defaultValue: JSON | null;
  sortOrder: number;
  isShared: boolean;
  isUnversioned: boolean;
  isRequired: boolean;
  regex: string | null;
  minLength: number | null;
  maxLength: number | null;
  minValue: number | null;
  maxValue: number | null;
};

export default TemplateField;
