import CheckboxField from '@/components/Forms/Fields/Checkbox/Checkbox';
import SelectField from '@/components/Forms/Fields/Select/SelectField';
import TextField from '@/components/Forms/Fields/Text/Text';
import FormContainer from '@/components/Forms/FormContainer/FormContainer';
import TemplateDesignerSubmit from '@/components/Forms/Submissions/TemplateUpdate/TemplateDesignerSubmit';
import useFieldTypes from '@/hooks/useFieldTypes';
import { buildTemplateDesignerDefaultValues } from '@/utils/buildDefaultValues';
import HistoryToggleOffIcon from '@mui/icons-material/HistoryToggleOff';
import ShareIcon from '@mui/icons-material/Share';
import {
  Box,
  Paper,
  Skeleton,
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
  Tooltip,
  Typography,
} from '@mui/material';
import { Fragment } from 'react/jsx-runtime';
import { TemplateEditorProps } from './TemplateSettings';

export default function TemplateDesigner(props: TemplateEditorProps) {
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
  if (!defaultValues) return <></>;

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
            {template.groups.map((group, groupIndex) => (
              <Fragment key={group.node.id}>
                <TableRow sx={{ '&:last-child td, &:last-child th': { border: 0 } }}>
                  <TableCell component="th" scope="row" colSpan={6}>
                    <TextField
                      name={`groups.${groupIndex}.name`}
                      rules={{ required: 'Name is required' }}
                      styles={{ marginBottom: 0 }}
                    />
                  </TableCell>
                </TableRow>
                {group.fields.map((field, fieldIndex) => (
                  <TableRow
                    key={field.id}
                    sx={{ '&:last-child td, &:last-child th': { border: 0 } }}
                  >
                    <TableCell>
                      <TextField
                        name={`groups.${groupIndex}.fields.${fieldIndex}.name`}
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
                          name={`groups.${groupIndex}.fields.${fieldIndex}.type`}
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
                        name={`groups.${groupIndex}.fields.${fieldIndex}.source`}
                        styles={{ marginBottom: 0 }}
                      />
                    </TableCell>
                    <TableCell align="center">
                      <CheckboxField
                        name={`groups.${groupIndex}.fields.${fieldIndex}.isShared`}
                        styles={{ marginBottom: 0 }}
                      />
                    </TableCell>
                    <TableCell align="center">
                      <CheckboxField
                        name={`groups.${groupIndex}.fields.${fieldIndex}.isUnversioned`}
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
