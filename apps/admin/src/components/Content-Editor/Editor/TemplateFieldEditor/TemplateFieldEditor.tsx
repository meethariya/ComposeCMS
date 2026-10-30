'use client';

import CheckboxField from '@/components/Forms/Fields/Checkbox/Checkbox';
import NumberInput from '@/components/Forms/Fields/Number/Number';
import SelectField, { SelectOption } from '@/components/Forms/Fields/Select/SelectField';
import TextField from '@/components/Forms/Fields/Text/Text';
import TextArea from '@/components/Forms/Fields/TextArea/TextArea';
import FormContainer from '@/components/Forms/FormContainer/FormContainer';
import TemplatefieldSubmit from '@/components/Forms/Submissions/TemplateFieldUpdate/TemplateFieldSubmit';
import { useNodeContext } from '@/contexts/nodeContext';
import { GetFieldTypesQuery } from '@/graphql/queries/fieldTypes.generated';
import {
  GetTemplateFieldByNodeIdDocument,
  GetTemplateFieldByNodeIdQuery,
} from '@/graphql/queries/templates.generated';
import useFieldTypes from '@/hooks/useFieldTypes';
import { buildTemplateFieldDefaultValues } from '@/utils/buildDefaultValues';
import { useQuery } from '@apollo/client/react';
import Box from '@mui/material/Box';
import Divider from '@mui/material/Divider';
import Skeleton from '@mui/material/Skeleton';
import Stack from '@mui/material/Stack';
import Typography from '@mui/material/Typography';
import { useMemo } from 'react';
import { useFormContext, useWatch } from 'react-hook-form';
import FieldResolver, { getValidationRules } from '../../../../atoms/FieldResolver/FieldResolver';
import FieldWrapper from '../../../../atoms/FieldWrapper/FieldWrapper';

export default function TemplateFieldEditor() {
  const { node } = useNodeContext();

  const { data, loading, error } = useQuery(GetTemplateFieldByNodeIdDocument, {
    variables: {
      nodeId: node?.id ?? 'DEFAULT-UUID',
    },
    skip: !node || node.nodeType !== 'TEMPLATE_FIELD',
  });

  const { fieldTypes, loading: fieldTypeLoading, error: fieldTypeError } = useFieldTypes();

  const templateField = data?.templateField;

  if (loading || fieldTypeLoading) return <FormSkeleton />;

  if (error || fieldTypeError)
    return (
      <Typography>
        Error loading item: {JSON.stringify(error?.message ?? fieldTypeError?.message)}
      </Typography>
    );

  if (!templateField) return <></>;

  const defaultValues = buildTemplateFieldDefaultValues(templateField);
  return (
    <FormContainer key={`form-${templateField.id}`} defaultValues={defaultValues}>
      <Box
        sx={{
          display: 'flex',
          justifyContent: 'space-between',
          alignItems: 'center',
          width: '100%',
          marginBottom: '2rem',
        }}
      >
        <Typography variant="h3">{templateField.node.displayName}</Typography>
        <Box
          sx={{
            display: 'flex',
            justifyContent: 'flex-end',
            alignItems: 'center',
            gap: '1rem',
          }}
        >
          <TemplatefieldSubmit />
        </Box>
      </Box>
      <FieldWrapper
        displayName="Name"
        description="Name of the field"
        isShared
        isUnversioned
        id={templateField.id + '-name'}
        name="name"
        isRequired
      >
        <TextField
          name="name"
          id={templateField.id + '-name'}
          rules={{
            required: 'Name is required',
          }}
        />
      </FieldWrapper>
      <FieldWrapper
        displayName="Display name"
        description="Display name of the field"
        isShared
        isUnversioned
        id={templateField.id + '-display-name'}
        name="displayName"
        isRequired={false}
      >
        <TextField name="displayName" id={templateField.id + '-display-name'} />
      </FieldWrapper>
      <FieldWrapper
        displayName="Description"
        name="description"
        description="Description of the field"
        isRequired={false}
        isShared
        isUnversioned
        id={templateField.id + '-description'}
      >
        <TextArea name="description" id={templateField.id + '-description'} />
      </FieldWrapper>
      <FieldWrapper
        displayName="Sort Order"
        name="sortOrder"
        description="Ascending order"
        isRequired={true}
        isShared
        isUnversioned
        id={templateField.id + '-sortOrder'}
      >
        <NumberInput name="sortOrder" id={templateField.id + '-sortOrder'} />
      </FieldWrapper>

      <Divider sx={{ borderWidth: 1, margin: '2rem 0' }} />

      <RenderProperties templateField={templateField} fieldTypes={fieldTypes} />

      <Divider sx={{ borderWidth: 1, margin: '2rem 0' }} />

      <FieldWrapper
        displayName="Is Required"
        name="isRequired"
        description="Is the field required?"
        isRequired={false}
        isShared
        isUnversioned
        id={templateField.id + '-required'}
      >
        <CheckboxField
          name="isRequired"
          id={templateField.id + '-required'}
          styles={{
            marginBottom: 0,
          }}
        />
      </FieldWrapper>

      <FieldWrapper
        displayName="Regex"
        description="Regex for validation of the field value"
        isShared
        isUnversioned
        id={templateField.id + '-regex'}
        name="regex"
        isRequired={false}
      >
        <TextField name="regex" id={templateField.id + '-regex'} />
      </FieldWrapper>
      <FieldWrapper
        displayName="Min Length"
        name="minLength"
        description="Minimum length of the value for validation"
        isRequired={false}
        isShared
        isUnversioned
        id={templateField.id + '-minLength'}
      >
        <NumberInput name="minLength" id={templateField.id + '-minLength'} />
      </FieldWrapper>
      <FieldWrapper
        displayName="Max Length"
        name="maxLength"
        description="Maximum length of the value for validation"
        isRequired={false}
        isShared
        isUnversioned
        id={templateField.id + '-maxLength'}
      >
        <NumberInput name="maxLength" id={templateField.id + '-maxLength'} />
      </FieldWrapper>
      <FieldWrapper
        displayName="Min value"
        name="minValue"
        description="Minimum value of the input for validation"
        isRequired={false}
        isShared
        isUnversioned
        id={templateField.id + '-minValue'}
      >
        <NumberInput name="minValue" id={templateField.id + '-minValue'} />
      </FieldWrapper>
      <FieldWrapper
        displayName="Max value"
        name="maxValue"
        description="Maximum value of the input for validation"
        isRequired={false}
        isShared
        isUnversioned
        id={templateField.id + '-maxValue'}
      >
        <NumberInput name="maxValue" id={templateField.id + '-maxValue'} />
      </FieldWrapper>
    </FormContainer>
  );
}

function RenderProperties({
  templateField,
  fieldTypes,
}: {
  templateField: NonNullable<GetTemplateFieldByNodeIdQuery['templateField']>;
  fieldTypes: GetFieldTypesQuery['fieldTypes'];
}) {
  const { control } = useFormContext();

  const options: SelectOption[] = useMemo(
    () =>
      fieldTypes?.map((field) => {
        return { label: field.displayName, value: field.id };
      }) ?? [],
    [fieldTypes]
  );

  const fieldTypeId = useWatch({
    control,
    name: 'fieldTypeId',
  });

  const selectedFieldType = useMemo(
    () => fieldTypes?.find((x) => x.id === fieldTypeId) ?? templateField.fieldType,
    [fieldTypes, fieldTypeId, templateField]
  );

  const fieldTypeName = selectedFieldType?.name?.trim()?.toLowerCase() ?? '';

  const hasHierarchy = fieldTypeName === 'droptree' || fieldTypeName === 'treelist';

  const multiple = fieldTypeName === 'multilist' || fieldTypeName === 'treelist';

  return (
    <>
      <FieldWrapper
        displayName="Field type"
        name="fieldType"
        description="Type of the value of the field."
        isRequired={true}
        isShared
        isUnversioned
        id="fieldTypeId"
      >
        <SelectField
          name="fieldTypeId"
          id="fieldTypeId"
          rules={{ required: 'Type is required' }}
          options={options}
        />
      </FieldWrapper>
      <FieldWrapper
        displayName="Source"
        description="Source path of the field. Useful for Node Picker type of fields."
        isShared
        isUnversioned
        id={templateField.id + '-source'}
        name="source"
        isRequired
      >
        <TextField id={templateField.id + '-source'} name="source" />
      </FieldWrapper>
      <FieldResolver
        id="defaultValue"
        description="Default value of the field."
        isShared
        isUnversioned
        displayName="Default Value"
        name="defaultValue"
        source={null}
        isRequired={false}
        hasHierarchy={hasHierarchy}
        multiple={multiple}

        type={selectedFieldType}
        rules={getValidationRules(templateField)}
      />
      <FieldWrapper
        displayName="Is Shared"
        name="isShared"
        description="Is the field type shared value?"
        isRequired={false}
        isShared
        isUnversioned
        id={templateField.id + '-isShared'}
      >
        <CheckboxField name="isShared" id={templateField.id + '-isShared'} />
      </FieldWrapper>
      <FieldWrapper
        displayName="Is Unversioned"
        name="isUnversioned"
        description="Is the field type Unversioned value?"
        isRequired={false}
        isShared
        isUnversioned
        id={templateField.id + '-Unversioned'}
      >
        <CheckboxField
          name="isUnversioned"
          id={templateField.id + '-Unversioned'}
          styles={{
            marginBottom: 0,
          }}
        />
      </FieldWrapper>
    </>
  );
}

function FormSkeleton() {
  return (
    <Box sx={{ width: '100%' }}>
      {/* Header: Title on Left, Action Button on Right */}
      <Box
        sx={{
          display: 'flex',
          justifyContent: 'space-between',
          alignItems: 'center',
          width: '100%',
          marginBottom: '2rem',
        }}
      >
        <Skeleton variant="text" width="30%" height={48} />
        <Box
          sx={{
            display: 'flex',
            justifyContent: 'flex-end',
            alignItems: 'center',
            gap: '1rem',
          }}
        >
          <Skeleton variant="rounded" width={120} height={36} />
          <Skeleton variant="rounded" width={120} height={36} />
        </Box>
      </Box>

      {/* Section 1: Basic Info */}
      <Stack spacing={3}>
        <FieldWrapperSkeleton labelWidth="80px" descWidth="140px" inputHeight={56} />
        <FieldWrapperSkeleton labelWidth="110px" descWidth="180px" inputHeight={56} />
        <FieldWrapperSkeleton labelWidth="95px" descWidth="160px" inputHeight={112} />
        <FieldWrapperSkeleton labelWidth="85px" descWidth="120px" inputHeight={56} />
      </Stack>

      <Divider sx={{ borderWidth: 1, margin: '2rem 0' }} />

      {/* Section 2: Type, Source, Resolvers, & Flags */}
      <Stack spacing={3}>
        {/* Field type (SelectField) */}
        <FieldWrapperSkeleton labelWidth="90px" descWidth="210px" inputHeight={56} />

        {/* Source (TextField) */}
        <FieldWrapperSkeleton labelWidth="70px" descWidth="340px" inputHeight={56} />

        {/* Default Value (FieldResolver) */}
        <FieldWrapperSkeleton labelWidth="110px" descWidth="190px" inputHeight={56} />

        {/* Is Shared (CheckboxField) */}
        <CheckboxFieldSkeleton labelWidth="80px" descWidth="200px" />

        {/* Is Unversioned (CheckboxField) */}
        <CheckboxFieldSkeleton labelWidth="115px" descWidth="240px" />
      </Stack>

      <Divider sx={{ borderWidth: 1, margin: '2rem 0' }} />

      {/* Section 3: Validation Constraints */}
      <Stack spacing={3}>
        <FieldWrapperSkeleton labelWidth="65px" descWidth="280px" inputHeight={56} />
        <FieldWrapperSkeleton labelWidth="90px" descWidth="290px" inputHeight={56} />
        <FieldWrapperSkeleton labelWidth="95px" descWidth="295px" inputHeight={56} />
        <FieldWrapperSkeleton labelWidth="80px" descWidth="275px" inputHeight={56} />
        <FieldWrapperSkeleton labelWidth="85px" descWidth="280px" inputHeight={56} />
      </Stack>
    </Box>
  );
}

function FieldWrapperSkeleton({
  labelWidth,
  descWidth,
  inputHeight = 56,
}: {
  labelWidth: string;
  descWidth: string;
  inputHeight?: number;
}) {
  return (
    <Box>
      <Skeleton variant="text" width={labelWidth} height={20} sx={{ mb: 0.5 }} />
      <Skeleton variant="text" width={descWidth} height={16} sx={{ mb: 1 }} />
      <Skeleton variant="rounded" width="100%" height={inputHeight} />
    </Box>
  );
}

function CheckboxFieldSkeleton({
  labelWidth,
  descWidth,
}: {
  labelWidth: string;
  descWidth: string;
}) {
  return (
    <Box>
      <Skeleton variant="text" width={labelWidth} height={20} sx={{ mb: 0.5 }} />
      <Skeleton variant="text" width={descWidth} height={16} sx={{ mb: 1 }} />
      <Skeleton variant="rounded" width={20} height={20} sx={{ borderRadius: 0.5 }} />
    </Box>
  );
}
