import { useNodeContext } from '@/contexts/nodeContext';
import { GetItemPresentationDocument } from '@/graphql/queries/items.generated';
import { useQuery } from '@apollo/client/react';
import Box from '@mui/material/Box';
import Grid from '@mui/material/Grid';
import Skeleton from '@mui/material/Skeleton';
import Stack from '@mui/material/Stack';
import Typography from '@mui/material/Typography';
import PresentationPlaceholderEditor from '../Presentation/PresentationPlaceholderEditor';

export default function ItemPresentation() {
  const { node } = useNodeContext();

  const { data, loading, error } = useQuery(GetItemPresentationDocument, {
    variables: {
      nodeId: node?.id ?? 'DEFAULT-UUID',
    },
    skip: !node || node.nodeType !== 'ITEM',
  });
  const item = data?.item;
  const presentation = item?.presentation;

  if (loading) return <FormSkeleton />;

  if (error) return <Typography>Error loading item: {JSON.stringify(error.message)}</Typography>;

  if (!presentation) return <Typography>No layout available for this item</Typography>;

  return (
    <Box component="section" sx={{ p: 1, border: 1, borderColor: 'divider' }}>
      <Typography sx={{ marginBottom: 1 }} variant="body1">
        Layout
      </Typography>
      <Box sx={{ display: 'flex', flexDirection: 'column', gap: '1rem', flexWrap: 'nowrap' }}>
        {presentation.placeholders.map((placeholder) => {
          return (
            <PresentationPlaceholderEditor
              key={placeholder.id}
              placeholder={placeholder}
              itemId={item.id}
            />
          );
        })}
      </Box>
    </Box>
  );
}

function FormSkeleton() {
  return (
    <Box sx={{ width: '100%', mx: 'auto', p: 3 }}>
      {/* Action Buttons */}
      <Stack direction="row" spacing={2} sx={{ justifyContent: 'flex-end' }}>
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
        <Stack direction="row" spacing={1} sx={{ alignItems: 'center' }}>
          <Skeleton variant="circular" width={24} height={24} />
          <Skeleton variant="text" width="50%" height={20} />
        </Stack>
      </Stack>
    </Box>
  );
}
