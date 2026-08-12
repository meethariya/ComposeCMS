import CheckboxField from '@/components/Forms/Fields/Checkbox/Checkbox';
import DateField from '@/components/Forms/Fields/Date/Date';
import DateTimeField from '@/components/Forms/Fields/DateTime/DateTime';
import NumberInput from '@/components/Forms/Fields/Number/Number';
import RichText from '@/components/Forms/Fields/RichText/RichText';
import TextField from '@/components/Forms/Fields/Text/Text';
import TextArea from '@/components/Forms/Fields/TextArea/TextArea';
import FieldProps from '@/types/Fields/FieldProps';
import type FieldType from '@/types/FieldType';
import { StorageType } from '@/types/FieldType';
import TemplateField from '@/types/TemplateField';
import { Typography } from '@mui/material';
import type { SxProps, Theme } from '@mui/material/styles';
import { type RegisterOptions } from 'react-hook-form';

type Props = {
  label: string;
  name: string;
  description: string | null;
  source: string | null;
  value?: unknown;
  isShared: boolean;
  isUnversioned: boolean;

  disabled?: boolean;
  rules?: RegisterOptions;
  styles?: SxProps<Theme>;

  type: FieldType;
};

const KNOWN_FIELDS: Record<string, (props: FieldProps) => React.JSX.Element> = {
  checkbox: (fieldProps: FieldProps) => <CheckboxField {...fieldProps} />,
  date: (fieldProps: FieldProps) => <DateField {...fieldProps} />,
  datetime: (fieldProps: FieldProps) => <DateTimeField {...fieldProps} />,
  integer: (fieldProps: FieldProps) => <NumberInput {...fieldProps} />,
  multi_line_text: (fieldProps: FieldProps) => <TextArea {...fieldProps} />,
  number: (fieldProps: FieldProps) => <NumberInput {...fieldProps} />,
  rich_text: (fieldProps: FieldProps) => <RichText {...fieldProps} />,
  single_line_text: (fieldProps: FieldProps) => <TextField {...fieldProps} />,
  // "droplink": TreeViewField
  // "droptree": TreeViewField
  // "multilist": TreeViewField
  // "treelist": TreeViewField
  // "file": FilePicker
  // "general_link": CustomLink
  // "image": ImagePicker
};

const STORAGE_FIELDS: Record<StorageType, (props: FieldProps) => React.JSX.Element> = {
  [StorageType.STRING]: (props) => <TextField {...props} />,
  [StorageType.BOOLEAN]: (props) => <CheckboxField {...props} />,
  [StorageType.DATETIME]: (props) => <DateTimeField {...props} />,
  [StorageType.FLOAT]: (props) => <NumberInput {...props} />,
  [StorageType.INTEGER]: (props) => <NumberInput {...props} />,
  [StorageType.UUID]: (props) => <TextField {...props} />,
  [StorageType.JSON]: (props) => (
    <Typography variant="body1">{JSON.stringify(props, undefined, 4)}</Typography>
  ),
};

export default function FieldResolver(props: Props) {
  const fieldProps: FieldProps = {
    label: props.label,
    name: props.name,
    description: props.description,
    isShared: props.isShared,
    isUnversioned: props.isUnversioned,
    disabled: props.disabled,
    rules: props.rules,
    styles: props.styles,
    defaultValue: props.value,
  };

  const field = KNOWN_FIELDS[props.type.name];
  if (field) return field(fieldProps);

  const unkown_field = STORAGE_FIELDS[props.type.storageType];
  if (unkown_field) return unkown_field(fieldProps);

  return <Typography variant="body1">No available field type.</Typography>;
}

export const getValidationRules = (templateField: TemplateField): RegisterOptions => {
  const rules: RegisterOptions = {};
  const label = templateField.displayName ?? templateField.name;

  if (templateField.isRequired) {
    rules.required = `${label} is required.`;
  }

  if (templateField.regex) {
    rules.pattern = {
      value: new RegExp(templateField.regex),
      message: `${label} must match the required format.`,
    };
  }

  if (templateField.minLength != null) {
    rules.minLength = {
      value: templateField.minLength,
      message: `${label} must be at least ${templateField.minLength} characters long.`,
    };
  }

  if (templateField.maxLength != null) {
    rules.maxLength = {
      value: templateField.maxLength,
      message: `${label} must be no more than ${templateField.maxLength} characters long.`,
    };
  }

  if (templateField.minValue != null) {
    rules.min = {
      value: templateField.minValue,
      message: `${label} must be at least ${templateField.minValue}.`,
    };
  }

  if (templateField.maxValue != null) {
    rules.max = {
      value: templateField.maxValue,
      message: `${label} must be no more than ${templateField.maxValue}.`,
    };
  }

  return rules;
};
