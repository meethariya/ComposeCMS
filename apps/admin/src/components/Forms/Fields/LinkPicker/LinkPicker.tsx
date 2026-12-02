'use client';

import { NodePickerTree } from '@/components/Forms/Fields/NodePicker/NodePicker';
import { GetAllNodesDocument, NodeType } from '@/graphql/queries/nodes.generated';
import FieldProps from '@/types/Fields/FieldProps';
import GeneralLinkValue from '@/types/Fields/GeneralLink';
import { useQuery } from '@apollo/client/react';
import {
  Box,
  Button,
  Dialog,
  DialogActions,
  DialogContent,
  DialogTitle,
  FormControl,
  FormControlLabel,
  FormHelperText,
  FormLabel,
  MenuItem,
  OutlinedInput,
  Radio,
  RadioGroup,
  Select,
  TextField,
  Typography,
} from '@mui/material';
import { Dispatch, JSX, SetStateAction, useState } from 'react';
import {
  ControllerFieldState,
  ControllerRenderProps,
  FieldValues,
  useController,
} from 'react-hook-form';

type LinkPickerProps = FieldProps & {
  source?: string | null;
  allowedNodeTypes?: Set<NodeType>;
  hasHierarchy?: boolean;
};

type DialogProps = LinkPickerProps & {
  open: boolean;
  setOpen: Dispatch<SetStateAction<boolean>>;
  field: ControllerRenderProps<FieldValues, string>;
  fieldState: ControllerFieldState;
};

const BLANK_LINK_VALUE: GeneralLinkValue = {
  type: 'external',
  url: null,
  reference_id: null,
  title: '',
  target: null,
};

export default function LinkPicker(props: LinkPickerProps) {
  const [open, setOpen] = useState(false);
  const { field, fieldState } = useController({
    name: props.name,
    disabled: props.disabled,
    rules: props.rules,
  });

  return (
    <>
      <FormControl fullWidth error={!!fieldState.error}>
        <OutlinedInput
          {...field}
          readOnly
          fullWidth
          size="small"
          id={props.id}
          name={props.name}
          disabled={props.disabled}
          value={field.value ? field.value.title : ''}
          placeholder="Select link"
          slotProps={{ input: { sx: { cursor: 'pointer' } } }}
          sx={{ marginBottom: '1rem', ...props.styles }}
          onClick={() => setOpen(true)}
          onBlur={(event) => {
            field.onBlur();
            props.onBlur?.(event as React.FocusEvent<HTMLInputElement>);
          }}
        />
        {fieldState.error?.message && <FormHelperText>{fieldState.error.message}</FormHelperText>}
      </FormControl>
      <LinkPickerDialog
        {...props}
        field={field}
        fieldState={fieldState}
        open={open}
        setOpen={setOpen}
      />
    </>
  );
}

function LinkPickerDialog(props: DialogProps): JSX.Element {
  const [tempValue, setTempValue] = useState<GeneralLinkValue>(
    (props.field.value as GeneralLinkValue) ?? BLANK_LINK_VALUE
  );
  const source = props.source ?? process.env.NEXT_PUBLIC_DEFAULT_ROOT_PATH ?? '/root';
  const selectedId = tempValue.reference_id ? String(tempValue.reference_id) : null;
  const { data } = useQuery(GetAllNodesDocument, {
    variables: { ids: selectedId ? [selectedId] : [] },
    skip: !selectedId,
  });
  const selectedNode = data?.nodes[0];

  const handleClose = (reason: 'backdropClick' | 'escapeKeyDown' | 'submit' | 'cancel') => {
    if (reason === 'submit') props.field.onChange(tempValue);
    props.setOpen(false);
  };

  const isValid = Boolean(
    (tempValue?.title?.trim() ?? '') &&
    ((tempValue.type === 'internal' && tempValue.reference_id) ||
      (tempValue.type === 'external' && tempValue.url))
  );

  return (
    <Dialog
      open={props.open}
      onClose={(_, reason) => handleClose(reason)}
      scroll="paper"
      maxWidth="md"
      slotProps={{ paper: { sx: { minWidth: '50vw', minHeight: '50vh' } } }}
    >
      <DialogTitle>Link Picker</DialogTitle>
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
        <Box
          sx={{
            flex: '1 1 50%',
            borderRight: '1px solid',
            padding: '0 1rem',
            display: 'flex',
            flexDirection: 'column',
            justifyContent: 'center',
            alignItems: 'center',
            gap: '0.5rem',
            textAlign: 'center',
            overflowWrap: 'anywhere',
          }}
        >
          <LinkDisplayer link={tempValue} selectedNode={selectedNode} />
        </Box>
        <Box
          sx={{
            flex: '1 1 50%',
            display: 'flex',
            flexDirection: 'column',
            gap: '1rem',
            justifyContent: 'flex-start',
            alignItems: 'flex-start',
            padding: '0 1rem',
          }}
        >
          <LinkForm tempValue={tempValue} setTempValue={setTempValue} />
          {tempValue.type === 'internal' && (
            <Box sx={{ width: '100%', minHeight: '12rem', overflow: 'auto' }}>
              <FormLabel>Internal page</FormLabel>
              <NodePickerTree
                path={source}
                hasHierarchy={props.hasHierarchy ?? true}
                allowedNodeTypes={props.allowedNodeTypes}
                onClick={(node, event) => {
                  event.preventDefault();
                  event.stopPropagation();
                  setTempValue((value) => ({
                    ...value,
                    title: value.title ?? node.displayName,
                    reference_id: node.id as GeneralLinkValue['reference_id'],
                    url: null,
                  }));
                }}
              />
            </Box>
          )}
        </Box>
      </DialogContent>
      <DialogActions>
        <Button variant="outlined" onClick={() => setTempValue(BLANK_LINK_VALUE)}>
          Clear all
        </Button>
        <Button variant="outlined" onClick={() => handleClose('cancel')}>
          Cancel
        </Button>
        <Button variant="contained" onClick={() => handleClose('submit')} disabled={!isValid}>
          Save
        </Button>
      </DialogActions>
    </Dialog>
  );
}

function LinkDisplayer({
  link,
  selectedNode,
}: {
  link: GeneralLinkValue;
  selectedNode?: { id: string; displayName: string };
}) {
  if (
    !link.title ||
    (link.type === 'internal' && !link.reference_id) ||
    (link.type === 'external' && !link.url)
  ) {
    return <Typography color="text.secondary">No link selected</Typography>;
  }

  return (
    <>
      <Typography variant="h6">{link.title}</Typography>
      <Typography color="text.secondary">
        {link.type === 'internal'
          ? (selectedNode?.displayName ?? String(link.reference_id))
          : link.url}
      </Typography>
      {link.target && <Typography color="text.secondary">Target: {link.target}</Typography>}
    </>
  );
}

function LinkForm({
  tempValue,
  setTempValue,
}: {
  tempValue: GeneralLinkValue;
  setTempValue: Dispatch<SetStateAction<GeneralLinkValue>>;
}) {
  return (
    <>
      <FormControl>
        <FormLabel id="link-type-label">Type</FormLabel>
        <RadioGroup
          row
          aria-labelledby="link-type-label"
          value={tempValue.type}
          onChange={(event) => {
            const type = event.target.value as GeneralLinkValue['type'];
            setTempValue((value) => ({
              ...value,
              type,
              url: type === 'external' ? value.url : null,
              reference_id: type === 'internal' ? value.reference_id : null,
            }));
          }}
        >
          <FormControlLabel value="internal" control={<Radio />} label="Internal" />
          <FormControlLabel value="external" control={<Radio />} label="External" />
        </RadioGroup>
      </FormControl>
      {tempValue.type === 'external' && (
        <TextField
          id="link-url-input"
          label="URL"
          value={tempValue.url ?? ''}
          type="url"
          fullWidth
          required
          onChange={(event: React.ChangeEvent<HTMLInputElement>) => {
            setTempValue((value) => ({ ...value, url: event.target.value || null }));
          }}
        />
      )}
      <TextField
        id="link-title-input"
        label="Title"
        value={tempValue.title}
        fullWidth
        required
        onChange={(event: React.ChangeEvent<HTMLInputElement>) => {
          setTempValue((value) => ({ ...value, title: event.target.value }));
        }}
      />
      <FormControl fullWidth>
        <FormLabel id="link-target-label">Target</FormLabel>
        <Select
          labelId="link-target-label"
          value={tempValue.target ?? ''}
          size="small"
          displayEmpty
          onChange={(event) => {
            setTempValue((value) => ({
              ...value,
              target: (event.target.value || null) as GeneralLinkValue['target'],
            }));
          }}
        >
          <MenuItem value="">Default</MenuItem>
          <MenuItem value="_self">Same window</MenuItem>
          <MenuItem value="_blank">New window</MenuItem>
          <MenuItem value="_parent">Parent frame</MenuItem>
          <MenuItem value="_top">Top frame</MenuItem>
        </Select>
      </FormControl>
    </>
  );
}
