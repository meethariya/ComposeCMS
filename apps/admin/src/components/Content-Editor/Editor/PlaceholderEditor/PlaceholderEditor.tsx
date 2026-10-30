import NodePicker from '@/components/Forms/Fields/NodePicker/NodePicker';
import NumberInput from '@/components/Forms/Fields/Number/Number';
import TextField from '@/components/Forms/Fields/Text/Text';
import TextArea from '@/components/Forms/Fields/TextArea/TextArea';
import FormContainer from '@/components/Forms/FormContainer/FormContainer';
import PlaceholderUpdateSubmit from '@/components/Forms/Submissions/PlaceholderUpdate/PlaceholderUpdateSubmit';
import { useNodeContext } from '@/contexts/nodeContext';
import { NodeType } from '@/graphql/queries/nodes.generated';
import { GetPlaceholderByNodeIdDocument } from '@/graphql/queries/placeholder.generated';
import { buildPlaceholderDefaultValues } from '@/utils/buildDefaultValues';
import { useQuery } from '@apollo/client/react';
import Box from '@mui/material/Box';
import Divider from '@mui/material/Divider';
import Skeleton from '@mui/material/Skeleton';
import Stack from '@mui/material/Stack';
import Typography from '@mui/material/Typography';
import FieldWrapper from '../../../../atoms/FieldWrapper/FieldWrapper';

const ALLOWED_NODE_TYPES = new Set<NodeType>(['RENDERING']);

export default function PlaceholderEditor() {
  const { node } = useNodeContext();

  const { data, loading, error } = useQuery(GetPlaceholderByNodeIdDocument, {
    variables: { nodeId: node?.id ?? 'DEFAULT-UUID' },
    skip: !node || node.nodeType !== 'PLACEHOLDER',
  });

  const placeholder = data?.placeholder;

  if (loading) return <FormSkeleton />;

  if (error)
    return (
      <Typography>
        Error loading {node?.nodeType}: {JSON.stringify(error.message)}
      </Typography>
    );

  if (!placeholder) return <></>;

  return (
    <FormContainer
      key={`form-${placeholder.id}`}
      defaultValues={buildPlaceholderDefaultValues(placeholder)}
    >
      <Box
        sx={{
          display: 'flex',
          justifyContent: 'space-between',
          alignItems: 'center',
          width: '100%',
          marginBottom: '2rem',
        }}
      >
        <Typography variant="h3">{placeholder.node.displayName}</Typography>
        <Box
          sx={{ display: 'flex', justifyContent: 'flex-end', alignItems: 'center', gap: '1rem' }}
        >
          <PlaceholderUpdateSubmit />
        </Box>
      </Box>

      <FieldWrapper
        displayName="Name"
        description="Name of the placeholder"
        isShared
        isUnversioned
        id={`${placeholder.id}-name`}
        name="name"
        isRequired
      >
        <TextField
          name="name"
          id={`${placeholder.id}-name`}
          rules={{ required: 'Name is required' }}
        />
      </FieldWrapper>
      <FieldWrapper
        displayName="Display name"
        description="Display name of the placeholder"
        isShared
        isUnversioned
        id={`${placeholder.id}-display-name`}
        name="displayName"
        isRequired
      >
        <TextField name="displayName" id={`${placeholder.id}-display-name`} />
      </FieldWrapper>
      <FieldWrapper
        displayName="Description"
        name="description"
        description="Description of the placeholder"
        isRequired={false}
        isShared
        isUnversioned
        id={`${placeholder.id}-description`}
      >
        <TextArea name="description" id={`${placeholder.id}-description`} />
      </FieldWrapper>
      <FieldWrapper
        displayName="Sort Order"
        name="sortOrder"
        description="Ascending order"
        isRequired
        isShared
        isUnversioned
        id={`${placeholder.id}-sort_order`}
      >
        <NumberInput name="sortOrder" id={`${placeholder.id}-sort_order`} />
      </FieldWrapper>

      <Divider sx={{ borderWidth: 1, margin: '2rem 0' }} />

      <FieldWrapper
        displayName="Key"
        name="key"
        description="Key used to identify the placeholder"
        isRequired
        isShared
        isUnversioned
        id={`${placeholder.id}-key`}
      >
        <TextField
          name="key"
          id={`${placeholder.id}-key`}
          rules={{ required: 'Key is required' }}
        />
      </FieldWrapper>
      <FieldWrapper
        displayName="Allowed renderings"
        name="allowedRenderingIds"
        description="Renderings that can be used in this placeholder"
        isRequired={false}
        isShared
        isUnversioned
        id={`${placeholder.id}-allowed-renderings`}
      >
        <NodePicker
          allowedNodeTypes={ALLOWED_NODE_TYPES}
          hasHierarchy
          multiple
          source={(process.env.NEXT_PUBLIC_DEFAULT_ROOT_PATH ?? '/root') + '/renderings'}
          name="allowedRenderingIds"
          id={`${placeholder.id}-allowed-renderings`}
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
        <FieldWrapperSkeleton labelWidth="40px" descWidth="180px" />
        <FieldWrapperSkeleton labelWidth="140px" descWidth="280px" />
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
