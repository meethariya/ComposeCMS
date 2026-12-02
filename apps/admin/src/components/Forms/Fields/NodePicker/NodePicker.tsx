'use client';

import ContentNode, { ContentNodeChildren, NodeClickEvent } from '@/atoms/ContentNode/ContentNode';
import { NodeDataType } from '@/contexts/nodeContext';
import { GetAllNodesDocument, GetNodeDocument, NodeType } from '@/graphql/queries/nodes.generated';
import FieldProps from '@/types/Fields/FieldProps';
import { droplinkTypeCaster, multilistTypeCaster } from '@/utils/CastFieldType';
import { showWarning } from '@/utils/snackbar';
import { useQuery } from '@apollo/client/react';
import { FormControl, FormHelperText, Skeleton, Typography } from '@mui/material';
import Box from '@mui/material/Box';
import Button from '@mui/material/Button';
import Chip from '@mui/material/Chip';
import Dialog from '@mui/material/Dialog';
import DialogActions from '@mui/material/DialogActions';
import DialogContent from '@mui/material/DialogContent';
import DialogTitle from '@mui/material/DialogTitle';
import Select from '@mui/material/Select';
import type { KeyboardEvent, MouseEvent } from 'react';
import { Dispatch, JSX, SetStateAction, useState } from 'react';
import { FieldError, useController } from 'react-hook-form';

type NodeOnChange = (value: string | string[] | null) => void;

type NodeData = {
  id: string;
  displayName: string;
};

type Props = FieldProps & {
  source?: string | null;
  allowedNodeTypes?: Set<NodeType>;
  multiple: boolean;
  hasHierarchy: boolean;
};

type NodeInputProps = {
  id?: string;
  name: string;
  source: string;
  multiple: boolean;
  value: unknown;
  onChange: NodeOnChange;
  error?: FieldError;
  helperText?: string;
  allowedNodeTypes?: Set<NodeType>;
  hasHierarchy: boolean;
  onBlur?: (event: React.FocusEvent<HTMLElement>) => void;
  fieldOnBlur: () => void;
};

type DialogProps = {
  open: boolean;
  setOpen: Dispatch<SetStateAction<boolean>>;

  tempValue: NodeData[];
  setTempValue: Dispatch<SetStateAction<NodeData[]>>;

  onChange: NodeOnChange;

  source: string;
  allowedNodeTypes?: Set<NodeType>;
  multiple: boolean;
  hasHierarchy: boolean;
};

export default function NodePicker(props: Props) {
  const source = props.source ?? process.env.NEXT_PUBLIC_DEFAULT_ROOT_PATH ?? '/root';

  const { field, fieldState } = useController({
    name: props.name,
    disabled: props.disabled,
    rules: props.rules,
  });

  return (
    <NodeInput
      {...props}
      source={source}
      value={field.value}
      onChange={field.onChange}
      error={fieldState.error}
      helperText={fieldState.error?.message}
      fieldOnBlur={field.onBlur}
    />
  );
}
function droplinkHelper(value: unknown) {
  const val = droplinkTypeCaster(value);
  if (val) return [val];
  else return null;
}

function NodeInput(props: NodeInputProps) {
  const [open, setOpen] = useState(false);
  const selectedIds = props.multiple
    ? multilistTypeCaster(props.value)
    : droplinkHelper(props.value);

  const { data, loading } = useQuery(GetAllNodesDocument, {
    variables: {
      ids: selectedIds ?? [],
    },
    skip: !selectedIds?.length,
  });
  const selectedNodes = data?.nodes ?? [];
  const [tempValue, setTempValue] = useState<NodeData[]>(selectedNodes);

  function handleOpen(e: MouseEvent | KeyboardEvent) {
    if (loading) return;
    if ('key' in e) {
      if (e.key !== 'Enter' && e.key !== ' ') return;
    }

    e.preventDefault();
    setTempValue(selectedNodes);
    setOpen(true);
  }

  return (
    <>
      <FormControl fullWidth error={!!props.error}>
        <Select
          labelId={props.id ?? props.name}
          multiple={props.multiple}
          value={props.multiple ? (selectedIds ?? []) : selectedIds?.length ? selectedIds[0] : ''}
          open={false}
          error={!!props.error}
          size="small"
          sx={{
            width: '100%',
            height: 'fit-content',
            marginBottom: '1rem',
          }}
          renderValue={() => (
            <Box sx={{ display: 'flex', gap: 0.5, flexWrap: 'wrap' }}>
              {loading ? (
                <Chip label={<Skeleton variant="text" width={120} />} size="small" />
              ) : selectedNodes.length ? (
                selectedNodes.map((node) => (
                  <Chip key={node.id} label={node.displayName} size="small" />
                ))
              ) : (
                <Typography>No value selected</Typography>
              )}
            </Box>
          )}
          onMouseDown={handleOpen}
          onKeyDown={handleOpen}
          onBlur={(e) => {
            props.fieldOnBlur();
            props.onBlur?.(e as React.FocusEvent<HTMLInputElement>);
          }}
        />
        {props.helperText && <FormHelperText>{props.helperText}</FormHelperText>}
      </FormControl>
      <NodeDialog
        {...props}
        open={open}
        setOpen={setOpen}
        tempValue={tempValue}
        setTempValue={setTempValue}
      />
    </>
  );
}

function NodeDialog(props: DialogProps) {
  const { open, setOpen, tempValue, setTempValue } = props;

  function nodeClick(node: NodeDataType, event: MouseEvent<HTMLButtonElement>) {
    event.preventDefault();
    event.stopPropagation();

    const existingNode = tempValue.find((n) => n.id === node.id);

    if (existingNode) return;

    if (
      props.allowedNodeTypes &&
      props.allowedNodeTypes.size &&
      !props.allowedNodeTypes.has(node.nodeType)
    ) {
      showWarning('Invalid Nodetype selected.');
      return;
    }
    if (props.multiple)
      setTempValue((val) => [...val, { id: node.id, displayName: node.displayName }]);
    else
      setTempValue([
        {
          id: node.id,
          displayName: node.displayName,
        },
      ]);
  }

  const handleClose = (reason: 'backdropClick' | 'escapeKeyDown' | 'submit' | 'cancel') => {
    if (reason === 'submit') {
      const ids = tempValue.map((v) => v.id);

      props.onChange(props.multiple ? ids : ids.length ? ids[0] : null);
    }
    setOpen(false);
  };

  return (
    <Dialog
      open={open}
      onClose={(_, reason) => handleClose(reason)}
      scroll="paper"
      maxWidth={'md'}
      slotProps={{
        paper: {
          sx: {
            minWidth: '50vw',
            minHeight: '50vh',
          },
        },
      }}
    >
      <DialogTitle>Node Picker</DialogTitle>
      <DialogContent
        dividers
        sx={{
          position: 'relative',
          display: 'flex',
          flexDirection: 'row',
          flexWrap: 'nowrap',
          gap: '0.25rem',
        }}
      >
        <Box sx={{ flex: '1 1 50%' }}>
          <NodePickerTree
            path={props.source}
            onClick={nodeClick}
            hasHierarchy={props.hasHierarchy ?? false}
            allowedNodeTypes={props.allowedNodeTypes}
          />
        </Box>
        <Box sx={{ position: 'sticky', top: 0, flex: '1 1 50%' }}>
          {tempValue.length ? (
            <Box
              component="ul"
              sx={{
                display: 'flex',
                flexDirection: 'row',
                justifyContent: 'flex-start',
                alignItems: 'flex-start',
                flexWrap: 'wrap',
                listStyle: 'none',
                gap: '0.25rem',
                p: 0.5,
                m: 0,
              }}
            >
              {tempValue.map((data) => {
                return (
                  <li key={data.id}>
                    <Chip
                      label={data.displayName}
                      onDelete={() => setTempValue((val) => val.filter((v) => v.id !== data.id))}
                    />
                  </li>
                );
              })}
            </Box>
          ) : (
            <Typography gutterBottom>Nothing selected</Typography>
          )}
        </Box>
      </DialogContent>
      <DialogActions>
        <Button variant="outlined" onClick={() => setTempValue([])}>
          Clear all
        </Button>
        <Button variant="outlined" onClick={() => handleClose('cancel')}>
          Cancel
        </Button>
        <Button variant="contained" onClick={() => handleClose('submit')}>
          Save
        </Button>
      </DialogActions>
    </Dialog>
  );
}

export function NodePickerTree({
  path,
  onClick,
  hasHierarchy,
  allowedNodeTypes,
  allowedNodes,
}: {
  path: string;
  onClick: NodeClickEvent;
  hasHierarchy: boolean;
  allowedNodeTypes?: Set<NodeType>;
  allowedNodes?: Set<string>;
}): JSX.Element {
  const { data, loading, error } = useQuery(GetNodeDocument, {
    variables: { path },
  });

  const node = data?.node;
  if (loading) return <Skeleton />;
  if (error) return <Typography>Error fetching data</Typography>;

  if (hasHierarchy)
    return (
      <ContentNode
        onClick={onClick}
        defaultExpanded
        hasHierarchy
        depth={0}
        path={path}
        allowedNodeTypes={allowedNodeTypes}
        allowedNodes={allowedNodes}
      />
    );

  if (!node) return <></>;

  return (
    <ContentNodeChildren
      depth={0}
      hasHierarchy={hasHierarchy}
      onClick={onClick}
      parentId={node.id}
      allowedNodeTypes={allowedNodeTypes}
      allowedNodes={allowedNodes}
    />
  );
}
