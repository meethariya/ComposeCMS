import NodePicker from '@/components/Forms/Fields/NodePicker/NodePicker';
import NumberInput from '@/components/Forms/Fields/Number/Number';
import TextField from '@/components/Forms/Fields/Text/Text';
import TextArea from '@/components/Forms/Fields/TextArea/TextArea';
import FormContainer from '@/components/Forms/FormContainer/FormContainer';
import LayoutUpdateSubmit from '@/components/Forms/Submissions/LayoutUpdate/LayoutUpdateSubmit';
import { useNodeContext } from '@/contexts/nodeContext';
import { GetLayoutByNodeIdDocument } from '@/graphql/queries/layout.generated';
import { NodeType } from '@/graphql/queries/nodes.generated';
import { buildLayoutDefaultValues } from '@/utils/buildDefaultValues';
import { useQuery } from '@apollo/client/react';
import Box from '@mui/material/Box';
import Divider from '@mui/material/Divider';
import Skeleton from '@mui/material/Skeleton';
import Stack from '@mui/material/Stack';
import Typography from '@mui/material/Typography';
import FieldWrapper from '../../../../atoms/FieldWrapper/FieldWrapper';

const ALLOWED_NODE_TYPES = new Set<NodeType>(['PLACEHOLDER']);

export default function LayoutEditor() {
  const { node } = useNodeContext();
  const { data, loading, error } = useQuery(GetLayoutByNodeIdDocument, {
    variables: { nodeId: node?.id ?? 'DEFAULT-UUID' },
    skip: !node || node.nodeType !== 'LAYOUT',
  });
  const layout = data?.layout;

  if (loading) return <FormSkeleton />;
  if (error)
    return (
      <Typography>
        Error loading {node?.nodeType}: {JSON.stringify(error.message)}
      </Typography>
    );
  if (!layout) return <></>;

  return (
    <FormContainer key={`form-${layout.id}`} defaultValues={buildLayoutDefaultValues(layout)}>
      <Box
        sx={{
          display: 'flex',
          justifyContent: 'space-between',
          alignItems: 'center',
          width: '100%',
          marginBottom: '2rem',
        }}
      >
        <Typography variant="h3">{layout.node.displayName}</Typography>
        <Box
          sx={{ display: 'flex', justifyContent: 'flex-end', alignItems: 'center', gap: '1rem' }}
        >
          <LayoutUpdateSubmit />
        </Box>
      </Box>

      <FieldWrapper
        displayName="Name"
        description="Name of the layout"
        isShared
        isUnversioned
        id={`${layout.id}-name`}
        name="name"
        isRequired
      >
        <TextField name="name" id={`${layout.id}-name`} rules={{ required: 'Name is required' }} />
      </FieldWrapper>
      <FieldWrapper
        displayName="Display name"
        description="Display name of the layout"
        isShared
        isUnversioned
        id={`${layout.id}-display-name`}
        name="displayName"
        isRequired
      >
        <TextField name="displayName" id={`${layout.id}-display-name`} />
      </FieldWrapper>
      <FieldWrapper
        displayName="Description"
        name="description"
        description="Description of the layout"
        isRequired={false}
        isShared
        isUnversioned
        id={`${layout.id}-description`}
      >
        <TextArea name="description" id={`${layout.id}-description`} />
      </FieldWrapper>
      <FieldWrapper
        displayName="Sort Order"
        name="sortOrder"
        description="Ascending order"
        isRequired
        isShared
        isUnversioned
        id={`${layout.id}-sort_order`}
      >
        <NumberInput name="sortOrder" id={`${layout.id}-sort_order`} />
      </FieldWrapper>

      <Divider sx={{ borderWidth: 1, margin: '2rem 0' }} />
      <FieldWrapper
        displayName="Placeholders"
        name="placeholderIds"
        description="Placeholders available in this layout"
        isRequired={false}
        isShared
        isUnversioned
        id={`${layout.id}-placeholders`}
      >
        <NodePicker
          allowedNodeTypes={ALLOWED_NODE_TYPES}
          hasHierarchy
          multiple
          source={(process.env.NEXT_PUBLIC_DEFAULT_ROOT_PATH ?? '/root') + '/placeholders'}
          name="placeholderIds"
          id={`${layout.id}-placeholders`}
        />
      </FieldWrapper>
    </FormContainer>
  );
}

function FormSkeleton() {
  return (
    <Box sx={{ width: '100%' }}>
      <Box
        sx={{
          display: 'flex',
          justifyContent: 'space-between',
          alignItems: 'center',
          width: '100%',
          marginBottom: '2rem',
        }}
      >
        <Skeleton variant="text" width="25%" height={48} />
        <Box
          sx={{ display: 'flex', justifyContent: 'flex-end', alignItems: 'center', gap: '1rem' }}
        >
          <Skeleton variant="rounded" width={120} height={36} />
          <Skeleton variant="rounded" width={120} height={36} />
        </Box>
      </Box>
      <Stack spacing={3}>
        <FieldWrapperSkeleton labelWidth="60px" descWidth="140px" />
        <FieldWrapperSkeleton labelWidth="100px" descWidth="170px" />
        <FieldWrapperSkeleton labelWidth="90px" descWidth="150px" inputHeight={112} />
        <FieldWrapperSkeleton labelWidth="80px" descWidth="110px" />
        <FieldWrapperSkeleton labelWidth="100px" descWidth="240px" />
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
