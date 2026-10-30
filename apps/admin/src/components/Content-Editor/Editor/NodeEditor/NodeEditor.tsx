import NumberInput from '@/components/Forms/Fields/Number/Number';
import TextField from '@/components/Forms/Fields/Text/Text';
import TextArea from '@/components/Forms/Fields/TextArea/TextArea';
import FormContainer from '@/components/Forms/FormContainer/FormContainer';
import NodeEditorSubmit from '@/components/Forms/Submissions/NodeUpdate/NodeEditorSubmit';
import { useNodeContext } from '@/contexts/nodeContext';
import { GetFolderDocument } from '@/graphql/queries/nodes.generated';
import { buildNodeDefaultValues } from '@/utils/buildDefaultValues';
import { useQuery } from '@apollo/client/react';
import Box from '@mui/material/Box';
import Grid from '@mui/material/Grid';
import Skeleton from '@mui/material/Skeleton';
import Stack from '@mui/material/Stack';
import Typography from '@mui/material/Typography';
import FieldWrapper from '../../../../atoms/FieldWrapper/FieldWrapper';

export default function NodeEditor() {
  const { node } = useNodeContext();

  const { data, loading, error } = useQuery(GetFolderDocument, {
    variables: {
      id: node?.id ?? 'DEFAULT-UUID',
    },
    skip: !node || (node.nodeType !== 'FOLDER' && node.nodeType !== 'TEMPLATE_FIELD_GROUP'),
  });

  const nodeData = data?.node;

  if (loading) return <FormSkeleton />;

  if (error)
    return (
      <Typography>
        Error loading ${node?.nodeType}: {JSON.stringify(error.message)}
      </Typography>
    );

  if (!nodeData) return <></>;

  const defaultValues = buildNodeDefaultValues(nodeData);
  return (
    <FormContainer key={`form-${nodeData.id}`} defaultValues={defaultValues}>
      <Box
        sx={{
          display: 'flex',
          justifyContent: 'space-between',
          alignItems: 'center',
          width: '100%',
          marginBottom: '2rem',
        }}
      >
        <Typography variant="h3">{nodeData.displayName}</Typography>
        <Box
          sx={{
            display: 'flex',
            justifyContent: 'flex-end',
            alignItems: 'center',
            gap: '1rem',
          }}
        >
          <NodeEditorSubmit />
        </Box>
      </Box>
      <FieldWrapper
        displayName="Name"
        description="Name of the item"
        isShared
        isUnversioned
        id={nodeData.id + '-name'}
        name="item_name"
        isRequired
      >
        <TextField
          name="item_name"
          id={nodeData.id + '-name'}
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
        id={nodeData.id + '-display-name'}
        name="item_display_name"
        isRequired
      >
        <TextField name="item_display_name" id={nodeData.id + '-display-name'} />
      </FieldWrapper>
      <FieldWrapper
        displayName="Description"
        name="item_description"
        description="Description of the item"
        isRequired={false}
        isShared
        isUnversioned
        id={nodeData.id + '-description'}
      >
        <TextArea name="item_description" id={nodeData.id + '-description'} />
      </FieldWrapper>
      <FieldWrapper
        displayName="Sort Order"
        name="item_sort_order"
        description="Ascending order"
        isRequired={true}
        isShared
        isUnversioned
        id={nodeData.id + '-sort_order'}
      >
        <NumberInput name="item_sort_order" id={nodeData.id + '-sort_order'} />
      </FieldWrapper>
    </FormContainer>
  );
}

function FormSkeleton() {
  return (
    <Box sx={{ width: '100%', mx: 'auto', p: 3 }}>
      {/* Action Buttons (Top Right) */}
      <Stack direction="row" spacing={2} sx={{ justifyContent: 'flex-end', mb: 3 }}>
        <Skeleton variant="rounded" width={100} height={40} />
        <Skeleton variant="rounded" width={120} height={40} />
      </Stack>

      <Stack spacing={3}>
        {/* Form Title & Subtitle */}
        <Box>
          <Skeleton variant="text" width="40%" height={40} />
          <Skeleton variant="text" width="65%" height={20} />
        </Box>

        {/* First Name & Last Name (Side-by-Side) */}
        <Grid container spacing={2}>
          <Grid size={{ xs: 12, sm: 6 }}>
            <Skeleton variant="text" width="30%" height={20} sx={{ mb: 1 }} />
            <Skeleton variant="rounded" height={56} />
          </Grid>
          <Grid size={{ xs: 12, sm: 6 }}>
            <Skeleton variant="text" width="30%" height={20} sx={{ mb: 1 }} />
            <Skeleton variant="rounded" height={56} />
          </Grid>
        </Grid>

        {/* Email Address Input */}
        <Box>
          <Skeleton variant="text" width="25%" height={20} sx={{ mb: 1 }} />
          <Skeleton variant="rounded" height={56} />
        </Box>

        {/* Dropdown Select Input */}
        <Box>
          <Skeleton variant="text" width="35%" height={20} sx={{ mb: 1 }} />
          <Skeleton variant="rounded" height={56} />
        </Box>

        {/* Multiline Textarea / Message Input */}
        <Box>
          <Skeleton variant="text" width="20%" height={20} sx={{ mb: 1 }} />
          <Skeleton variant="rounded" height={120} />
        </Box>

        {/* Checkbox / Agreement Row */}
        <Stack direction="row" spacing={1.5} sx={{ alignItems: 'center' }}>
          <Skeleton variant="rounded" width={20} height={20} sx={{ borderRadius: 0.5 }} />
          <Skeleton variant="text" width="50%" height={20} />
        </Stack>
      </Stack>
    </Box>
  );
}
