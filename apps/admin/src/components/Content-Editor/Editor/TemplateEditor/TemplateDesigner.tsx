'use client';

import CheckboxField from '@/components/Forms/Fields/Checkbox/Checkbox';
import SelectField, { SelectOption } from '@/components/Forms/Fields/Select/SelectField';
import TextField from '@/components/Forms/Fields/Text/Text';
import FormContainer from '@/components/Forms/FormContainer/FormContainer';
import TemplateDesignerSubmit from '@/components/Forms/Submissions/TemplateUpdate/TemplateDesignerSubmit';
import { DesignerContext, useDesignerContext } from '@/contexts/designerContext';
import useFieldTypes from '@/hooks/useFieldTypes';
import {
  buildTemplateDesignerDefaultValues,
  TemplateDesignerForm,
} from '@/utils/buildDefaultValues';
import HistoryToggleOffIcon from '@mui/icons-material/HistoryToggleOff';
import ShareIcon from '@mui/icons-material/Share';
import UndoIcon from '@mui/icons-material/Undo';
import {
  alpha,
  Box,
  Button,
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
import { useMemo, useState } from 'react';
import {
  useFieldArray,
  UseFieldArrayAppend,
  UseFieldArrayRemove,
  useFormContext,
  useWatch,
} from 'react-hook-form';
import { Fragment } from 'react/jsx-runtime';
import { TemplateEditorProps } from './TemplateSettings';

type GroupRowProps = {
  appendGroup: UseFieldArrayAppend<TemplateDesignerForm, 'groups'>;
  removeGroup: UseFieldArrayRemove;
  groupIndex: number;
  totalGroupsCount: number;
};

type FieldRowProps = {
  groupIndex: number;
  groupPendingDelete: boolean;

  appendField: UseFieldArrayAppend<TemplateDesignerForm, `groups.${number}.fields`>;
  removeField: UseFieldArrayRemove;
  fieldIndex: number;
  totalFieldsCount: number;
};

export default function TemplateDesigner(props: TemplateEditorProps) {
  const { template, loading, error } = props;
  const { fieldTypes, loading: fieldTypeLoading, error: fieldTypeError } = useFieldTypes();

  const options: SelectOption[] = useMemo(
    () =>
      fieldTypes?.map((field) => {
        return { label: field.displayName, value: field.id };
      }) ?? [],
    [fieldTypes]
  );

  const defaultValues = useMemo(() => {
    if (!template || !options.length) return undefined;
    return buildTemplateDesignerDefaultValues(options[0].value, template);
  }, [template, options]);

  if (loading || fieldTypeLoading) return <FormSkeleton />;

  if (error || fieldTypeError)
    return (
      <Typography>
        Error loading template: {JSON.stringify(error?.message ?? fieldTypeError?.message)}
      </Typography>
    );

  if (!template) return <></>;
  if (!options.length) return <></>;
  if (!defaultValues) return <></>;

  return (
    <FormContainer key={`form-${template.id}-designer`} defaultValues={defaultValues}>
      <DesignerContext.Provider value={{ options }}>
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
            <DesignerTable />
          </Table>
        </TableContainer>
      </DesignerContext.Provider>
    </FormContainer>
  );
}

function DesignerTable() {
  const { control } = useFormContext<TemplateDesignerForm>();
  const {
    append,
    remove,
    fields: groups,
  } = useFieldArray({
    control,
    name: 'groups',
  });

  return (
    <TableBody>
      {groups.map((group, groupIndex) => (
        <GroupRow
          key={group.id ?? `new-group-${groupIndex}`}
          appendGroup={append}
          removeGroup={remove}
          groupIndex={groupIndex}
          totalGroupsCount={groups.length}
        />
      ))}
    </TableBody>
  );
}

function GroupRow(props: GroupRowProps) {
  const { options } = useDesignerContext();
  const [pendingDelete, setPendingDelete] = useState<boolean>(false);

  const { control, resetField } = useFormContext<TemplateDesignerForm>();
  const group = useWatch({
    control,
    name: `groups.${props.groupIndex}`,
  });
  const { append: appendField, remove: removeField } = useFieldArray({
    control,
    name: `groups.${props.groupIndex}.fields`,
  });

  const removeGroup = () => {
    if (pendingDelete) return;

    if (group.name.trim()) return;

    if (!group.id) {
      if (props.groupIndex === props.totalGroupsCount - 1) return;

      group.fields.forEach((_, i) => removeField(i));

      queueMicrotask(() => {
        props.removeGroup(props.groupIndex);
      });

      return;
    }

    setPendingDelete(true);
  };

  const addGroup = () => {
    if (pendingDelete) return;
    if (group.id) return;

    if (props.groupIndex !== props.totalGroupsCount - 1) return;

    if (!group.name.trim()) return;

    appendField({
      name: '',
      type: options[0].value,
      source: '',
      isShared: false,
      isUnversioned: false,
    });

    props.appendGroup({
      name: '',
      fields: [],
    });
  };

  const handleOnBlur = () => {
    removeGroup();
    addGroup();
  };

  const handleUndo = () => {
    resetField(`groups.${props.groupIndex}.name`, {
      keepDirty: false,
      keepError: false,
      keepTouched: false,
    });
    setPendingDelete(false);
  };

  return (
    <Fragment key={props.groupIndex}>
      {pendingDelete && (
        <PendingDeleteOverlay message="This group will be deleted on save." onUndo={handleUndo} />
      )}
      <TableRow sx={{ '&:last-child td, &:last-child th': { border: 0 } }}>
        <TableCell component="th" scope="row" colSpan={6}>
          <TextField
            name={`groups.${props.groupIndex}.name`}
            rules={{
              validate: (value) =>
                pendingDelete ||
                (value as string)?.trim().length > 0 ||
                props.groupIndex === props.totalGroupsCount - 1 ||
                'Name is required',
            }}
            styles={{ marginBottom: 0 }}
            onBlur={handleOnBlur}
          />
        </TableCell>
      </TableRow>
      {group.fields.map((field, fieldIndex) => (
        <FieldRow
          key={field.id ?? `new-field-${fieldIndex}`}
          fieldIndex={fieldIndex}
          groupIndex={props.groupIndex}
          groupPendingDelete={pendingDelete}
          totalFieldsCount={group.fields.length}
          appendField={appendField}
          removeField={removeField}
        />
      ))}
    </Fragment>
  );
}

function FieldRow(props: FieldRowProps) {
  const { options } = useDesignerContext();

  const [pendingDelete, setPendingDelete] = useState<boolean>(false);
  const fieldPath = `groups.${props.groupIndex}.fields.${props.fieldIndex}` as const;

  const { control, resetField } = useFormContext<TemplateDesignerForm>();
  const field = useWatch({
    control,
    name: fieldPath,
  });

  const removeField = () => {
    if (pendingDelete) return;

    if (field.name.trim()) return;

    if (!field.id) {
      if (props.fieldIndex === props.totalFieldsCount - 1) return;

      props.removeField(props.fieldIndex);

      return;
    }

    setPendingDelete(true);
  };

  const addField = () => {
    if (pendingDelete) return;
    if (field.id) return;

    if (props.fieldIndex !== props.totalFieldsCount - 1) return;

    if (!field.name.trim()) return;

    props.appendField({
      name: '',
      type: options[0].value,
      source: '',
      isShared: false,
      isUnversioned: false,
    });
  };

  const handleOnBlur = () => {
    removeField();
    addField();
  };

  const handleUndo = () => {
    resetField(`${fieldPath}.name`, {
      keepDirty: false,
      keepError: false,
      keepTouched: false,
    });
    setPendingDelete(false);
  };

  return (
    <>
      {pendingDelete && (
        <PendingDeleteOverlay message="This field will be deleted on save." onUndo={handleUndo} />
      )}
      <TableRow
        key={props.fieldIndex}
        sx={{ '&:last-child td, &:last-child th': { border: 0 }, position: 'relative' }}
      >
        <TableCell>
          <TextField
            name={`${fieldPath}.name`}
            rules={{
              validate: (value) =>
                pendingDelete ||
                (value as string)?.trim().length > 0 ||
                props.fieldIndex === props.totalFieldsCount - 1 ||
                'Name is required',
            }}
            styles={{ marginBottom: 0 }}
            onBlur={handleOnBlur}
            disabled={props.groupPendingDelete || pendingDelete}
          />
        </TableCell>
        <TableCell>
          <SelectField
            name={`${fieldPath}.type`}
            rules={{ required: 'Type is required' }}
            styles={{
              marginBottom: 0,
              '& .MuiSelect-outlined.MuiInputBase-input': {
                fontSize: '10px',
              },
            }}
            options={options}
            disabled={props.groupPendingDelete || pendingDelete}
          />
        </TableCell>
        <TableCell>
          <TextField
            name={`${fieldPath}.source`}
            styles={{ marginBottom: 0 }}
            disabled={props.groupPendingDelete || pendingDelete}
          />
        </TableCell>
        <TableCell align="center">
          <CheckboxField
            name={`${fieldPath}.isShared`}
            styles={{ marginBottom: 0 }}
            disabled={props.groupPendingDelete || pendingDelete}
          />
        </TableCell>
        <TableCell align="center">
          <CheckboxField
            name={`${fieldPath}.isUnversioned`}
            styles={{ marginBottom: 0 }}
            disabled={props.groupPendingDelete || pendingDelete}
          />
        </TableCell>
      </TableRow>
    </>
  );
}

function PendingDeleteOverlay({ message, onUndo }: { message: string; onUndo: () => void }) {
  return (
    <TableRow>
      <TableCell
        colSpan={5}
        sx={{
          position: 'relative',
          p: 0,
          border: 0,
          height: 0,
        }}
      >
        <Paper
          elevation={12}
          sx={{
            position: 'absolute',
            left: '1%',
            right: 0,
            top: '16px',
            width: '98%',
            height: 56,
            zIndex: 2,
            display: 'flex',
            justifyContent: 'space-between',
            alignItems: 'center',
            px: 2,
            opacity: 0.8,
            backgroundColor: (theme) => alpha(theme.palette.background.paper, 0.8),
            boxShadow: '0 4px 30px rgba(0, 0, 0, 0.1)',
            backdropFilter: 'blur(4.1px)',
          }}
        >
          <Typography>{message}</Typography>

          <Button size="small" onClick={onUndo} startIcon={<UndoIcon />}>
            Undo
          </Button>
        </Paper>
      </TableCell>
    </TableRow>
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
