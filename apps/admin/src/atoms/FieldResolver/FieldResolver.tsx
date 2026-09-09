import CheckboxField from '@/components/Forms/Fields/Checkbox/Checkbox';
import DateField from '@/components/Forms/Fields/Date/Date';
import DateTimeField from '@/components/Forms/Fields/DateTime/DateTime';
import FilePicker from '@/components/Forms/Fields/FilePicker/FilePicker';
import ImagePicker from '@/components/Forms/Fields/ImagePicker/ImagePicker';
import LinkPicker from '@/components/Forms/Fields/LinkPicker/LinkPicker';
import NodePicker from '@/components/Forms/Fields/NodePicker/NodePicker';
import NumberInput from '@/components/Forms/Fields/Number/Number';
import RichText from '@/components/Forms/Fields/RichText/RichText';
import TextField from '@/components/Forms/Fields/Text/Text';
import TextArea from '@/components/Forms/Fields/TextArea/TextArea';
import { StorageType } from '@/graphql/queries/items.generated';
import { NodeType } from '@/graphql/queries/nodes.generated';
import FieldProps from '@/types/Fields/FieldProps';
import type FieldType from '@/types/FieldType';
import { KnownTypes } from '@/types/FieldType';
import {
  booleanTypeCaster,
  dateTimeTypeCaster,
  dateTypeCaster,
  droplinkTypeCaster,
  fileTypeCaster,
  generalLinkTypeCaster,
  imageTypeCaster,
  multilistTypeCaster,
  numberTypeCaster,
  textTypeCaster,
} from '@/utils/CastFieldType';
import { Typography } from '@mui/material';
import type { SxProps, Theme } from '@mui/material/styles';
import { type RegisterOptions } from 'react-hook-form';
import FieldWrapper from '../FieldWrapper/FieldWrapper';

type Props = {
  id: string;
  displayName: string;
  name: string;
  description: string | null;
  source: string | null;
  isShared: boolean;
  isUnversioned: boolean;
  isRequired: boolean;

  updatedAt?: string | null;

  disabled?: boolean;
  rules?: RegisterOptions;
  styles?: SxProps<Theme>;

  hasHierarchy?: boolean;
  multiple?: boolean;
  allowedNodeTypes?: Set<NodeType>;

  type: Pick<FieldType, 'name' | 'storageType'>;
};

type FieldDefinition = {
  component: (props: FieldProps) => React.JSX.Element;
  caster: (value: unknown) => unknown;
};

const KNOWN_FIELDS: Record<KnownTypes, FieldDefinition> = {
  checkbox: {
    component: (fieldProps: FieldProps) => <CheckboxField {...fieldProps} />,
    caster: booleanTypeCaster,
  },
  date: {
    component: (fieldProps: FieldProps) => <DateField {...fieldProps} />,
    caster: dateTypeCaster,
  },
  datetime: {
    component: (fieldProps: FieldProps) => <DateTimeField {...fieldProps} />,
    caster: dateTimeTypeCaster,
  },
  integer: {
    component: (fieldProps: FieldProps) => <NumberInput {...fieldProps} />,
    caster: numberTypeCaster,
  },
  multi_line_text: {
    component: (fieldProps: FieldProps) => <TextArea {...fieldProps} />,
    caster: textTypeCaster,
  },
  number: {
    component: (fieldProps: FieldProps) => <NumberInput {...fieldProps} />,
    caster: numberTypeCaster,
  },
  rich_text: {
    component: (fieldProps: FieldProps) => <RichText {...fieldProps} />,
    caster: textTypeCaster,
  },
  single_line_text: {
    component: (fieldProps: FieldProps) => <TextField {...fieldProps} />,
    caster: textTypeCaster,
  },
  droplink: {
    component: (fieldProps: FieldProps) => (
      <NodePicker {...fieldProps} hasHierarchy={false} multiple={false} />
    ),
    caster: droplinkTypeCaster,
  },
  droptree: {
    component: (fieldProps: FieldProps) => (
      <NodePicker {...fieldProps} hasHierarchy={true} multiple={false} />
    ),
    caster: droplinkTypeCaster,
  },
  multilist: {
    component: (fieldProps: FieldProps) => (
      <NodePicker {...fieldProps} hasHierarchy={false} multiple={true} />
    ),
    caster: multilistTypeCaster,
  },
  treelist: {
    component: (fieldProps: FieldProps) => (
      <NodePicker {...fieldProps} hasHierarchy={true} multiple={true} />
    ),
    caster: multilistTypeCaster,
  },
  image: {
    component: (fieldProps: FieldProps) => <ImagePicker {...fieldProps} />,
    caster: imageTypeCaster,
  },
  file: {
    component: (fieldProps: FieldProps) => <FilePicker {...fieldProps} />,
    caster: fileTypeCaster,
  },
  general_link: {
    component: (fieldProps: FieldProps) => <LinkPicker {...fieldProps} />,
    caster: generalLinkTypeCaster,
  },
};

const STORAGE_FIELDS: Record<StorageType, FieldDefinition> = {
  STRING: { component: (props) => <TextField {...props} />, caster: textTypeCaster },
  BOOLEAN: {
    component: (props) => <CheckboxField {...props} />,
    caster: booleanTypeCaster,
  },
  DATETIME: {
    component: (props) => <DateTimeField {...props} />,
    caster: dateTimeTypeCaster,
  },
  FLOAT: {
    component: (props) => <NumberInput {...props} />,
    caster: numberTypeCaster,
  },
  INTEGER: {
    component: (props) => <NumberInput {...props} />,
    caster: numberTypeCaster,
  },
  UUID: { component: (props) => <TextField {...props} />, caster: textTypeCaster },
  JSON: {
    component: (props) => (
      <Typography variant="body1">{JSON.stringify(props, undefined, 4)}</Typography>
    ),
    caster: textTypeCaster,
  },
};

function isKnownType(value: string): value is KnownTypes {
  return Object.values<string>(KnownTypes).includes(value);
}

export default function FieldResolver(props: Props) {
  if (isKnownType(props.type.name)) {
    const field = KNOWN_FIELDS[props.type.name];
    if (field)
      return (
        <FieldWrapper {...props}>{field.component({ ...props, name: props.id })}</FieldWrapper>
      );
  }

  const unkown_field = STORAGE_FIELDS[props.type.storageType];
  if (unkown_field)
    return (
      <FieldWrapper {...props}>{unkown_field.component({ ...props, name: props.id })}</FieldWrapper>
    );

  return <Typography variant="body1">No available field type.</Typography>;
}

type ValidationProps = {
  node: {
    displayName?: string;
    name: string;
  };
  isRequired: boolean | null;
  regex: string | null;
  minLength: number | null;
  maxLength: number | null;
  minValue: number | null;
  maxValue: number | null;
};

export const getValidationRules = (templateField: ValidationProps): RegisterOptions => {
  const rules: RegisterOptions = {};
  const label = templateField.node.displayName ?? templateField.node.name;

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

export const allTypeCaster = (
  fieldType: string,
  storageType: StorageType,
  value: unknown
): unknown => {
  if (isKnownType(fieldType)) {
    const field = KNOWN_FIELDS[fieldType];

    if (field) {
      return field.caster(value);
    }
  }

  const storageField = STORAGE_FIELDS[storageType];

  if (storageField) {
    return storageField.caster(value);
  }

  return value;
};
