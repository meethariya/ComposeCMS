'use client';

import CheckboxField from '@/components/Forms/Fields/Checkbox/Checkbox';
import NodePicker from '@/components/Forms/Fields/NodePicker/NodePicker';
import NumberInput from '@/components/Forms/Fields/Number/Number';
import SelectField from '@/components/Forms/Fields/Select/SelectField';
import TextField from '@/components/Forms/Fields/Text/Text';
import TextArea from '@/components/Forms/Fields/TextArea/TextArea';
import FormContainer from '@/components/Forms/FormContainer/FormContainer';
import TemplateDesignerSubmit from '@/components/Forms/Submissions/TemplateUpdate/TemplateDesignerSubmit';
import TemplateSettingsSubmit from '@/components/Forms/Submissions/TemplateUpdate/TemplateSettingsSubmit';
import { useNodeContext } from '@/contexts/nodeContext';
import { NodeType } from '@/graphql/queries/nodes.generated';
import {
  GetTemplateByNodeIdDocument,
  GetTemplateByNodeIdQuery,
} from '@/graphql/queries/templates.generated';
import useFieldTypes from '@/hooks/useFieldTypes';
import {
  buildTemplateDesignerDefaultValues,
  buildTemplateSettingsDefaultValues,
} from '@/utils/buildDefaultValues';
import { ErrorLike } from '@apollo/client';
import { useQuery } from '@apollo/client/react';
import DatasetIcon from '@mui/icons-material/Dataset';
import HistoryToggleOffIcon from '@mui/icons-material/HistoryToggleOff';
import SettingsSuggestIcon from '@mui/icons-material/SettingsSuggest';
import ShareIcon from '@mui/icons-material/Share';
import Box from '@mui/material/Box';
import Paper from '@mui/material/Paper';
import Skeleton from '@mui/material/Skeleton';
import Tab from '@mui/material/Tab';
import Table from '@mui/material/Table';
import TableBody from '@mui/material/TableBody';
import TableCell from '@mui/material/TableCell';
import TableContainer from '@mui/material/TableContainer';
import TableHead from '@mui/material/TableHead';
import TableRow from '@mui/material/TableRow';
import Tabs from '@mui/material/Tabs';
import Tooltip from '@mui/material/Tooltip';
import Typography from '@mui/material/Typography';
import { Fragment, useState } from 'react';
import FieldWrapper from '../FieldWrapper/FieldWrapper';

type Props = {
  template?: GetTemplateByNodeIdQuery['template'] | null;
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

  return (
    <Box sx={{ width: '100%' }}>
      <Box sx={{ borderBottom: 1, borderColor: 'divider' }}>
        <Tabs value={value} onChange={(_, v) => setValue(v)} aria-label="Template Editor">
          <Tab icon={<DatasetIcon />} iconPosition="start" label="Fields" {...a11yProps(0)} />
          <Tab
            icon={<SettingsSuggestIcon />}
            iconPosition="start"
            label="Settings"
            {...a11yProps(1)}
          />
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
    <Box sx={{ width: '100%' }}>
      {/* Top Action Button */}
      <Box
        sx={{
          display: 'flex',
          justifyContent: 'flex-end',
          alignItems: 'center',
          gap: '1rem',
          marginBottom: '2rem',
          width: '100%',
        }}
      >
        <Skeleton variant="rounded" width={100} height={40} />
        <Skeleton variant="rounded" width={100} height={40} />
      </Box>

      {/* Table Skeleton */}
      <TableContainer component={Paper}>
        <Table sx={{ width: '100%', tableLayout: 'fixed' }}>
          {/* Header */}
          <TableHead>
            <TableRow>
              <TableCell sx={{ width: '30%' }}>
                <Skeleton variant="text" width="40%" height={24} />
              </TableCell>
              <TableCell sx={{ width: '20%' }}>
                <Skeleton variant="text" width="50%" height={24} />
              </TableCell>
              <TableCell sx={{ width: '30%' }}>
                <Skeleton variant="text" width="40%" height={24} />
              </TableCell>
              <TableCell sx={{ width: '10%' }} align="center">
                <Skeleton variant="circular" width={20} height={20} sx={{ mx: 'auto' }} />
              </TableCell>
              <TableCell sx={{ width: '10%' }} align="center">
                <Skeleton variant="circular" width={20} height={20} sx={{ mx: 'auto' }} />
              </TableCell>
            </TableRow>
          </TableHead>

          {/* Body */}
          <TableBody>
            {[1, 2].map((groupIndex) => (
              <Fragment key={groupIndex}>
                {/* Group Header Row */}
                <TableRow>
                  <TableCell colSpan={6}>
                    <Skeleton variant="rounded" height={40} width="100%" />
                  </TableCell>
                </TableRow>

                {/* Field Rows for Group */}
                {[1, 2].map((fieldIndex) => (
                  <TableRow key={fieldIndex}>
                    {/* Name Input */}
                    <TableCell>
                      <Skeleton variant="rounded" height={40} width="100%" />
                    </TableCell>
                    {/* Type Select */}
                    <TableCell>
                      <Skeleton variant="rounded" height={40} width="100%" />
                    </TableCell>
                    {/* Source Input */}
                    <TableCell>
                      <Skeleton variant="rounded" height={40} width="100%" />
                    </TableCell>
                    {/* Is Shared Checkbox */}
                    <TableCell align="center">
                      <Skeleton
                        variant="rounded"
                        width={20}
                        height={20}
                        sx={{ borderRadius: 0.5, mx: 'auto' }}
                      />
                    </TableCell>
                    {/* Is Unversioned Checkbox */}
                    <TableCell align="center">
                      <Skeleton
                        variant="rounded"
                        width={20}
                        height={20}
                        sx={{ borderRadius: 0.5, mx: 'auto' }}
                      />
                    </TableCell>
                  </TableRow>
                ))}
              </Fragment>
            ))}
          </TableBody>
        </Table>
      </TableContainer>
    </Box>
  );
}

function TemplateDesigner(props: Props) {
  const { template, loading, error } = props;
  const defaultValues = buildTemplateDesignerDefaultValues(template);

  const { fieldTypes, loading: fieldTypeLoading, error: fieldTypeError } = useFieldTypes();

  const options = fieldTypes.map((val) => {
    return { label: val.displayName, value: val.id };
  });

  if (loading) return <FormSkeleton />;

  if (error)
    return <Typography>Error loading template: {JSON.stringify(error.message)}</Typography>;

  if (!template) return <></>;

  return (
    <FormContainer key={`form-${template.id}-designer`} defaultValues={defaultValues}>
      <Box
        sx={{
          display: 'flex',
          justifyContent: 'flex-end',
          alignItems: 'center',
          gap: '1rem',
          marginBottom: '2rem',
        }}
      >
        <TemplateDesignerSubmit />
      </Box>
      <TableContainer component={Paper}>
        <Table sx={{ width: '100%', tableLayout: 'fixed' }} aria-label="Template Designer">
          <TableHead>
            <TableRow>
              <TableCell sx={{ width: '30%' }}>Name</TableCell>
              <TableCell sx={{ width: '20%' }}>Type</TableCell>
              <TableCell sx={{ width: '30%' }}>Source</TableCell>
              <TableCell sx={{ width: '10%' }} align="center">
                <Tooltip title="Is Shared?">
                  <ShareIcon fontSize="small" />
                </Tooltip>
              </TableCell>
              <TableCell sx={{ width: '10%' }} align="center">
                <Tooltip title="Is Unversioned?">
                  <HistoryToggleOffIcon fontSize="small" />
                </Tooltip>
              </TableCell>
            </TableRow>
          </TableHead>
          <TableBody>
            {template.groups.map((group) => (
              <Fragment key={group.node.id}>
                <TableRow sx={{ '&:last-child td, &:last-child th': { border: 0 } }}>
                  <TableCell component="th" scope="row" colSpan={6}>
                    <TextField
                      name={`group##${group.node.id}##name`}
                      rules={{ required: 'Name is required' }}
                      styles={{ marginBottom: 0 }}
                    />
                  </TableCell>
                </TableRow>
                {group.fields.map((field) => (
                  <TableRow
                    key={field.id}
                    sx={{ '&:last-child td, &:last-child th': { border: 0 } }}
                  >
                    <TableCell>
                      <TextField
                        name={`group##${group.node.id}##field$$${field.id}$$name`}
                        rules={{ required: 'Name is required' }}
                        styles={{ marginBottom: 0 }}
                      />
                    </TableCell>
                    <TableCell>
                      {fieldTypeLoading ? (
                        <Skeleton />
                      ) : fieldTypeError ? (
                        <Typography>Error loading types</Typography>
                      ) : options.length ? (
                        <SelectField
                          name={`group##${group.node.id}##field$$${field.id}$$type`}
                          rules={{ required: 'Type is required' }}
                          styles={{
                            marginBottom: 0,
                            '& .MuiSelect-outlined.MuiInputBase-input': {
                              fontSize: '10px',
                            },
                          }}
                          options={options}
                        />
                      ) : (
                        <Skeleton />
                      )}
                    </TableCell>
                    <TableCell>
                      <TextField
                        name={`group##${group.node.id}##field$$${field.id}$$source`}
                        styles={{ marginBottom: 0 }}
                      />
                    </TableCell>
                    <TableCell align="center">
                      <CheckboxField
                        name={`group##${group.node.id}##field$$${field.id}$$isShared`}
                        styles={{ marginBottom: 0 }}
                      />
                    </TableCell>
                    <TableCell align="center">
                      <CheckboxField
                        name={`group##${group.node.id}##field$$${field.id}$$isUnversioned`}
                        styles={{ marginBottom: 0 }}
                      />
                    </TableCell>
                  </TableRow>
                ))}
              </Fragment>
            ))}
          </TableBody>
        </Table>
      </TableContainer>
    </FormContainer>
  );
}

function TemplateSettings(props: Props) {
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
