import NumberInput from '@/components/Forms/Fields/Number/Number';
import TextField from '@/components/Forms/Fields/Text/Text';
import TextArea from '@/components/Forms/Fields/TextArea/TextArea';
import FormContainer from '@/components/Forms/FormContainer/FormContainer';
import ItemEditorReset from '@/components/Forms/Submissions/ItemUpdate/ItemEditorReset';
import ItemEditorSubmit from '@/components/Forms/Submissions/ItemUpdate/ItemEditorSubmit';
import { useNodeContext } from '@/contexts/nodeContext';
import { GetItemByIdDocument } from '@/graphql/queries/items.generated';
import buildItemDefaultValues from '@/utils/buildItemDefaultValues';
import { useQuery } from '@apollo/client/react';
import ExpandMoreIcon from '@mui/icons-material/ExpandMore';
import Accordion from '@mui/material/Accordion';
import AccordionDetails from '@mui/material/AccordionDetails';
import AccordionSummary from '@mui/material/AccordionSummary';
import Box from '@mui/material/Box';
import Divider from '@mui/material/Divider';
import Grid from '@mui/material/Grid';
import Skeleton from '@mui/material/Skeleton';
import Stack from '@mui/material/Stack';
import Typography from '@mui/material/Typography';
import FieldResolver, { getValidationRules } from '../FieldResolver/FieldResolver';
import FieldWrapper from '../FieldWrapper/FieldWrapper';

export default function ItemEditor() {
  const { node } = useNodeContext();

  const { data, loading, error } = useQuery(GetItemByIdDocument, {
    variables: {
      nodeId: node?.id ?? 'DEFAULT-UUID',
    },
    skip: !node || node.nodeType !== 'ITEM',
  });

  const item = data?.item;

  if (loading) return <FormSkeleton />;

  if (error) return <Typography>Error loading item: {JSON.stringify(error.message)}</Typography>;

  if (!item) return <></>;

  const defaultValues = buildItemDefaultValues(item);
  return (
    <FormContainer key={`form-${item.id}`} defaultValues={defaultValues}>
      <Box
        sx={{
          display: 'flex',
          justifyContent: 'space-between',
          alignItems: 'center',
          width: '100%',
          marginBottom: '2rem',
        }}
      >
        <Typography variant="h3">{item.node.displayName}</Typography>
        <Box
          sx={{
            display: 'flex',
            justifyContent: 'flex-end',
            alignItems: 'center',
            gap: '1rem',
          }}
        >
          <ItemEditorSubmit />
          <ItemEditorReset />
        </Box>
      </Box>
      <FieldWrapper
        displayName="Name"
        description="Name of the item"
        isShared
        isUnversioned
        id={item.id + '-name'}
        name="item_name"
        isRequired
      >
        <TextField
          name="item_name"
          id={item.id + '-name'}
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
        id={item.id + '-display-name'}
        name="item_display_name"
        isRequired
      >
        <TextField name="item_display_name" id={item.id + '-display-name'} />
      </FieldWrapper>
      <FieldWrapper
        displayName="Description"
        name="item_description"
        description="Description of the item"
        isRequired={false}
        isShared
        isUnversioned
        id={item.id + '-description'}
      >
        <TextArea name="item_description" id={item.id + '-description'} />
      </FieldWrapper>
      <FieldWrapper
        displayName="Sort Order"
        name="item_sort_order"
        description="Ascending order"
        isRequired={true}
        isShared
        isUnversioned
        id={item.id + '-sort_order'}
      >
        <NumberInput name="item_sort_order" id={item.id + '-sort_order'} />
      </FieldWrapper>
      <Divider sx={{ borderWidth: 1, margin: '2rem 0' }} />
      <Typography variant="h4" sx={{ marginBottom: '2rem' }}>
        Fields
      </Typography>
      {item.groups.map((group, index) => {
        return (
          <Accordion
            key={group.node.id}
            defaultExpanded={!index}
            slotProps={{
              root: {
                sx: {
                  '&.Mui-expanded': {
                    margin: 0,
                  },
                },
              },
            }}
          >
            <AccordionSummary
              expandIcon={<ExpandMoreIcon />}
              aria-controls={`${group.node.id}-${group.node.name}-content`}
              id={`${group.node.id}-${group.node.name}-header`}
            >
              <Typography component="span">{group.node.displayName}</Typography>
            </AccordionSummary>
            <AccordionDetails
              className="field-iterator"
              sx={{
                display: 'flex',
                flexDirection: 'column',
                flexWrap: 'wrap',
                justifyContent: 'flex-start',
                alignItems: 'flex-start',
              }}
            >
              {group.fields.map((field) => {
                return (
                  <FieldResolver
                    key={field.templateField.id}
                    id={field.templateField.id}
                    description={field.templateField.node.description}
                    isShared={field.templateField.isShared}
                    isUnversioned={field.templateField.isUnversioned}
                    isRequired={field.templateField.isRequired}
                    displayName={
                      field.templateField.node.displayName ?? field.templateField.node.name
                    }
                    name={field.templateField.node.name}
                    updatedAt={field.updatedAt}
                    source={field.templateField.source}
                    type={field.templateField.fieldType}
                    disabled={false}
                    rules={getValidationRules(field.templateField)}
                  />
                );
              })}
            </AccordionDetails>
          </Accordion>
        );
      })}
    </FormContainer>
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
