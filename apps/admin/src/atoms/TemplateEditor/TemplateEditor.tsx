'use client';

import NodePicker from '@/components/Forms/Fields/NodePicker/NodePicker';
import NumberInput from '@/components/Forms/Fields/Number/Number';
import TextField from '@/components/Forms/Fields/Text/Text';
import TextArea from '@/components/Forms/Fields/TextArea/TextArea';
import FormContainer from '@/components/Forms/FormContainer/FormContainer';
import TemplateSettingsSubmit from '@/components/Forms/Submissions/TemplateUpdate/TemplateSettingsSubmit';
import { useNodeContext } from '@/contexts/nodeContext';
import { NodeType } from '@/graphql/queries/nodes.generated';
import {
  GetTemplateByNodeIdDocument,
  GetTemplateByNodeIdQuery,
} from '@/graphql/queries/templates.generated';
import { buildTemplateSettingsDefaultValues } from '@/utils/buildDefaultValues';
import { ErrorLike } from '@apollo/client';
import { useQuery } from '@apollo/client/react';
import Box from '@mui/material/Box';
import Grid from '@mui/material/Grid';
import Skeleton from '@mui/material/Skeleton';
import Stack from '@mui/material/Stack';
import Tab from '@mui/material/Tab';
import Tabs from '@mui/material/Tabs';
import Typography from '@mui/material/Typography';
import { useState } from 'react';
import FieldWrapper from '../FieldWrapper/FieldWrapper';

type Props = {
  template: GetTemplateByNodeIdQuery['template'];
  loading: boolean;
  error: ErrorLike | undefined;
};

type TabPanelProps = {
  children: React.ReactNode;
  value: number;
  index: number;
};

const ALLOWED_NODE_TYPES = new Set<NodeType>(['TEMPLATE']);

function TabPanel({ children, value, index }: TabPanelProps) {
  return (
    <div
      role="tabpanel"
      hidden={value !== index}
      id={`template-editor-tabpanel-${index}`}
      aria-labelledby={`template-editor-tab-${index}`}
    >
      {value === index && <Box sx={{ pt: 2 }}>{children}</Box>}
    </div>
  );
}

function a11yProps(index: number) {
  return {
    id: `template-editor-tab-${index}`,
    'aria-controls': `template-editor-tabpanel-${index}`,
  };
}

export default function TemplateEditor() {
  const [value, setValue] = useState(0);

  const { node } = useNodeContext();

  const { data, loading, error } = useQuery(GetTemplateByNodeIdDocument, {
    variables: {
      nodeId: node?.id ?? 'DEFAULT-UUID',
    },
    skip: !node || node.nodeType !== 'TEMPLATE',
  });

  const template = data?.template;

  if (loading) return <FormSkeleton />;

  if (error) return <Typography>Error loading item: {JSON.stringify(error.message)}</Typography>;

  if (!template) return <></>;

  return (
    <Box sx={{ width: '100%' }}>
      <Box sx={{ borderBottom: 1, borderColor: 'divider' }}>
        <Tabs value={value} onChange={(_, v) => setValue(v)} aria-label="Template Editor">
          <Tab label="Fields" {...a11yProps(0)} />
          <Tab label="Settings" {...a11yProps(1)} />
        </Tabs>
      </Box>
      <TabPanel value={value} index={0}>
        <TemplateDesigner error={error} loading={loading} template={template} />
      </TabPanel>

      <TabPanel value={value} index={1}>
        <TemplateSettings error={error} loading={loading} template={template} />
      </TabPanel>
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

function TemplateDesigner(props: Props) {
  return <code>{JSON.stringify(props.template, undefined, 2)}</code>;
}

function TemplateSettings(props: Props) {
  const template = props.template;
  const defaultValues = buildTemplateSettingsDefaultValues(template);

  if (!template) return <></>;

  return (
    <FormContainer key={`form-${template.id}`} defaultValues={defaultValues}>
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
    </FormContainer>
  );
}
