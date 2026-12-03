import NodePicker from '@/components/Forms/Fields/NodePicker/NodePicker';
import NumberInput from '@/components/Forms/Fields/Number/Number';
import TextField from '@/components/Forms/Fields/Text/Text';
import TextArea from '@/components/Forms/Fields/TextArea/TextArea';
import FormContainer from '@/components/Forms/FormContainer/FormContainer';
import TemplateSettingsSubmit from '@/components/Forms/Submissions/TemplateUpdate/TemplateSettingsSubmit';
import { NodeType } from '@/graphql/queries/nodes.generated';
import { GetTemplateByNodeIdQuery } from '@/graphql/queries/templates.generated';
import { buildTemplateSettingsDefaultValues } from '@/utils/buildDefaultValues';
import { ErrorLike } from '@apollo/client';
import { Box, Divider, Skeleton, Stack, Typography } from '@mui/material';
import FieldWrapper from '../../../../atoms/FieldWrapper/FieldWrapper';

const ALLOWED_NODE_TYPES = new Set<NodeType>(['TEMPLATE']);
const ALLOWED_LAYOUT_TYPE = new Set<NodeType>(['LAYOUT']);

export type TemplateEditorProps = {
  template?: GetTemplateByNodeIdQuery['template'] | null;
  loading: boolean;
  error: ErrorLike | undefined;
};

export default function TemplateSettings(props: TemplateEditorProps) {
  const { template, loading, error } = props;
  const defaultValues = buildTemplateSettingsDefaultValues(template);

  if (loading) return <FormSkeleton />;

  if (error)
    return <Typography>Error loading template: {JSON.stringify(error.message)}</Typography>;

  if (!template) return <></>;

  return (
    <FormContainer key={`form-${template.id}-settings`} defaultValues={defaultValues}>
      <Box
        sx={{
          display: 'flex',
          justifyContent: 'space-between',
          alignItems: 'center',
          width: '100%',
          marginBottom: '2rem',
        }}
      >
        <Typography variant="h3">{template.node.displayName}</Typography>
        <Box
          sx={{
            display: 'flex',
            justifyContent: 'flex-end',
            alignItems: 'center',
            gap: '1rem',
          }}
        >
          <TemplateSettingsSubmit />
        </Box>
      </Box>
      <FieldWrapper
        displayName="Name"
        description="Name of the item"
        isShared
        isUnversioned
        id={template.id + '-name'}
        name="name"
        isRequired
      >
        <TextField
          name="name"
          id={template.id + '-name'}
          rules={{
            required: 'Name is required',
          }}
        />
      </FieldWrapper>
      <FieldWrapper
        displayName="Display name"
        description="Display name of the item"
        isShared
        isUnversioned
        id={template.id + '-display-name'}
        name="displayName"
        isRequired
      >
        <TextField name="displayName" id={template.id + '-display-name'} />
      </FieldWrapper>
      <FieldWrapper
        displayName="Description"
        name="description"
        description="Description of the item"
        isRequired={false}
        isShared
        isUnversioned
        id={template.id + '-description'}
      >
        <TextArea name="description" id={template.id + '-description'} />
      </FieldWrapper>
      <FieldWrapper
        displayName="Sort Order"
        name="sortOrder"
        description="Ascending order"
        isRequired={true}
        isShared
        isUnversioned
        id={template.id + '-sort_order'}
      >
        <NumberInput name="sortOrder" id={template.id + '-sort_order'} />
      </FieldWrapper>

      <Divider sx={{ borderWidth: 1, margin: '2rem 0' }} />
      <FieldWrapper
        displayName="Base Templates"
        name="baseTemplates"
        description="Templates that are inherited for it's fields."
        isRequired={false}
        isShared
        isUnversioned
        id={template.id + '-base_templates'}
      >
        <NodePicker
          allowedNodeTypes={ALLOWED_NODE_TYPES}
          hasHierarchy
          multiple
          source={(process.env.NEXT_PUBLIC_DEFAULT_ROOT_PATH ?? '/root') + '/templates'}
          name="baseTemplates"
          id={template.id + '-base_templates'}
        />
      </FieldWrapper>
      <FieldWrapper
        displayName="Layout"
        name="layoutId"
        description="Layout of the items created by this template. It can be inherited"
        isRequired={false}
        isShared
        isUnversioned
        id={template.id + '-layout_id'}
      >
        <NodePicker
          allowedNodeTypes={ALLOWED_LAYOUT_TYPE}
          hasHierarchy
          multiple={false}
          source={(process.env.NEXT_PUBLIC_DEFAULT_ROOT_PATH ?? '/root') + '/layout/layouts'}
          name="layoutId"
          id={template.id + '-layout_id'}
        />
      </FieldWrapper>
    </FormContainer>
  );
}

function FormSkeleton() {
  return (
    <Box sx={{ width: '100%' }}>
      {/* Top Bar: Title on Left, Action Button on Right */}
      <Box
        sx={{
          display: 'flex',
          justify: 'space-between',
          alignItems: 'center',
          width: '100%',
          marginBottom: '2rem',
        }}
      >
        {/* Title (matches variant="h3") */}
        <Skeleton variant="text" width="30%" height={48} />

        {/* Submit Button Placeholder */}
        <Box
          sx={{
            display: 'flex',
            justify: 'flex-end',
            alignItems: 'center',
            gap: '1rem',
          }}
        >
          <Skeleton variant="rounded" width={120} height={36} />
          <Skeleton variant="rounded" width={120} height={36} />
        </Box>
      </Box>

      {/* Form Fields Stack */}
      <Stack spacing={3}>
        {/* Field 1: Name (TextField) */}
        <FieldWrapperSkeleton labelWidth="80px" descWidth="140px" inputHeight={56} />

        {/* Field 2: Display name (TextField) */}
        <FieldWrapperSkeleton labelWidth="110px" descWidth="180px" inputHeight={56} />

        {/* Field 3: Description (TextArea) */}
        <FieldWrapperSkeleton labelWidth="95px" descWidth="160px" inputHeight={112} />

        {/* Field 4: Sort Order (NumberInput) */}
        <FieldWrapperSkeleton labelWidth="85px" descWidth="120px" inputHeight={56} />

        {/* Field 5: Base Templates (NodePicker) */}
        <FieldWrapperSkeleton labelWidth="130px" descWidth="310px" inputHeight={56} />
      </Stack>
    </Box>
  );
}

{
  /* Helper Skeleton for FieldWrapper Structure */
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
      {/* Label Title */}
      <Skeleton variant="text" width={labelWidth} height={20} sx={{ mb: 0.5 }} />

      {/* Description Text */}
      <Skeleton variant="text" width={descWidth} height={16} sx={{ mb: 1 }} />

      {/* Input / Control */}
      <Skeleton variant="rounded" width="100%" height={inputHeight} />
    </Box>
  );
}
