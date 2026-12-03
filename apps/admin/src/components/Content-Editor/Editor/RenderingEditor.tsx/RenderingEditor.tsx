import NumberInput from '@/components/Forms/Fields/Number/Number';
import TextField from '@/components/Forms/Fields/Text/Text';
import TextArea from '@/components/Forms/Fields/TextArea/TextArea';
import FormContainer from '@/components/Forms/FormContainer/FormContainer';
import { useNodeContext } from '@/contexts/nodeContext';
import { buildRenderingDefaultValues } from '@/utils/buildDefaultValues';
import { useQuery } from '@apollo/client/react';
import Box from '@mui/material/Box';
import Skeleton from '@mui/material/Skeleton';
import Stack from '@mui/material/Stack';
import Typography from '@mui/material/Typography';
import FieldWrapper from '../../../../atoms/FieldWrapper/FieldWrapper';

import NodePicker from '@/components/Forms/Fields/NodePicker/NodePicker';
import RenderingEditorSubmit from '@/components/Forms/Submissions/RenderingUpdate/RenderingEditorUpdate';
import { NodeType } from '@/graphql/queries/nodes.generated';
import { GetRenderingByNodeIdDocument } from '@/graphql/queries/renderings.generated';
import Divider from '@mui/material/Divider';

const ALLOWED_NODE_TYPES = new Set<NodeType>(['TEMPLATE']);
const ALLOWED_NODE_TYPES_PLACEHOLDERS = new Set<NodeType>(['PLACEHOLDER']);

export default function RenderingEditor() {
  const { node } = useNodeContext();

  const { data, loading, error } = useQuery(GetRenderingByNodeIdDocument, {
    variables: {
      nodeId: node?.id ?? 'DEFAULT-UUID',
    },
    skip: !node || node.nodeType !== 'RENDERING',
  });

  const rendering = data?.rendering;

  if (loading) return <FormSkeleton />;

  if (error)
    return (
      <Typography>
        Error loading ${node?.nodeType}: {JSON.stringify(error.message)}
      </Typography>
    );

  if (!rendering) return <></>;

  const defaultValues = buildRenderingDefaultValues(rendering);

  return (
    <FormContainer key={`form-${rendering.id}`} defaultValues={defaultValues}>
      <Box
        sx={{
          display: 'flex',
          justifyContent: 'space-between',
          alignItems: 'center',
          width: '100%',
          marginBottom: '2rem',
        }}
      >
        <Typography variant="h3">{rendering.node.displayName}</Typography>
        <Box
          sx={{
            display: 'flex',
            justifyContent: 'flex-end',
            alignItems: 'center',
            gap: '1rem',
          }}
        >
          <RenderingEditorSubmit />
        </Box>
      </Box>
      <FieldWrapper
        displayName="Name"
        description="Name of the media"
        isShared
        isUnversioned
        id={rendering.id + '-name'}
        name="name"
        isRequired
      >
        <TextField
          name="name"
          id={rendering.id + '-name'}
          rules={{
            required: 'Name is required',
          }}
        />
      </FieldWrapper>
      <FieldWrapper
        displayName="Display name"
        description="Display name of the media"
        isShared
        isUnversioned
        id={rendering.id + '-display-name'}
        name="displayName"
        isRequired
      >
        <TextField name="displayName" id={rendering.id + '-display-name'} />
      </FieldWrapper>
      <FieldWrapper
        displayName="Description"
        name="description"
        description="Description of the media"
        isRequired={false}
        isShared
        isUnversioned
        id={rendering.id + '-description'}
      >
        <TextArea name="description" id={rendering.id + '-description'} />
      </FieldWrapper>
      <FieldWrapper
        displayName="Sort Order"
        name="sortOrder"
        description="Ascending order"
        isRequired={true}
        isShared
        isUnversioned
        id={rendering.id + '-sort_order'}
      >
        <NumberInput name="sortOrder" id={rendering.id + '-sort_order'} />
      </FieldWrapper>

      <Divider sx={{ borderWidth: 1, margin: '2rem 0' }} />

      <FieldWrapper
        displayName="Component Name"
        description="Name of the component. This will be used as the component name on the frontend as well."
        isShared
        isUnversioned
        id={rendering.id + '-componentName'}
        name="componentName"
        isRequired
      >
        <TextField
          name="componentName"
          id={rendering.id + '-componentName'}
          rules={{
            required: 'componentName is required',
          }}
        />
      </FieldWrapper>

      <FieldWrapper
        displayName="Data source template"
        name="datasourceTemplateId"
        description="Datasource template of the rendering. Instances will use this template for its content."
        isRequired={false}
        isShared
        isUnversioned
        id={rendering.id + '-datasourceTemplateId'}
      >
        <NodePicker
          allowedNodeTypes={ALLOWED_NODE_TYPES}
          hasHierarchy
          multiple={false}
          source={(process.env.NEXT_PUBLIC_DEFAULT_ROOT_PATH ?? '/root') + '/templates'}
          name="datasourceTemplateId"
          id={rendering.id + '-datasourceTemplateId'}
        />
      </FieldWrapper>

      <FieldWrapper
        displayName="Parameters template"
        name="parametersTemplateId"
        description="Parameters template of the rendering. Instances will use this template for its rendering instance specific configuration."
        isRequired={false}
        isShared
        isUnversioned
        id={rendering.id + '-parametersTemplateId'}
      >
        <NodePicker
          allowedNodeTypes={ALLOWED_NODE_TYPES}
          hasHierarchy
          multiple={false}
          source={(process.env.NEXT_PUBLIC_DEFAULT_ROOT_PATH ?? '/root') + '/templates'}
          name="parametersTemplateId"
          id={rendering.id + '-parametersTemplateId'}
        />
      </FieldWrapper>
      <FieldWrapper
        displayName="Placeholders"
        name="placeholderIds"
        description="Placeholders that could be rendered inside this rendering"
        isRequired={false}
        isShared
        isUnversioned
        id={`${rendering.id}-placeholders`}
      >
        <NodePicker
          allowedNodeTypes={ALLOWED_NODE_TYPES_PLACEHOLDERS}
          hasHierarchy
          multiple
          source={(process.env.NEXT_PUBLIC_DEFAULT_ROOT_PATH ?? '/root') + '/layout/placeholders'}
          name="placeholderIds"
          id={`${rendering.id}-placeholders`}
        />
      </FieldWrapper>
    </FormContainer>
  );
}

function FormSkeleton() {
  return (
    <Box sx={{ width: '100%' }}>
      {/* Top Header Bar */}
      <Box
        sx={{
          display: 'flex',
          justifyContent: 'space-between',
          alignItems: 'center',
          width: '100%',
          marginBottom: '2rem',
        }}
      >
        {/* Title (matches variant="h3") */}
        <Skeleton variant="text" width="25%" height={48} />

        {/* MediaEditorSubmit Button */}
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

      {/* FieldWrappers Stack */}
      <Stack spacing={3}>
        {/* Name */}
        <FieldWrapperSkeleton labelWidth="60px" descWidth="140px" inputHeight={56} />
        {/* Display Name */}
        <FieldWrapperSkeleton labelWidth="100px" descWidth="170px" inputHeight={56} />
        {/* Description (TextArea) */}
        <FieldWrapperSkeleton labelWidth="90px" descWidth="150px" inputHeight={112} />
        {/* Sort Order */}
        <FieldWrapperSkeleton labelWidth="80px" descWidth="110px" inputHeight={56} />
      </Stack>

      {/* Datasource template id */}
      <FieldWrapperSkeleton labelWidth="130px" descWidth="310px" inputHeight={56} />
      {/* Parameters template id */}
      <FieldWrapperSkeleton labelWidth="130px" descWidth="310px" inputHeight={56} />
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
