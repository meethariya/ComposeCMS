'use client';

import FieldProps from '@/types/Fields/FieldProps';
import FileValue from '@/types/Fields/File';
import {
  Box,
  Button,
  Dialog,
  DialogActions,
  DialogContent,
  DialogTitle,
  FormControl,
  FormHelperText,
  OutlinedInput,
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

type DialogProps = FieldProps & {
  open: boolean;
  setOpen: Dispatch<SetStateAction<boolean>>;

  field: ControllerRenderProps<FieldValues, string>;
  fieldState: ControllerFieldState;
};

const BLANK_FILE_VALUE: FileValue = {
  file_url: '',
  filename: '',
  size: null,
  mime_type: null,
};

export default function FilePicker(props: FieldProps) {
  const [open, setOpen] = useState<boolean>(false);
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
          value={field.value ? field.value.filename : ''}
          placeholder="Select file"
          slotProps={{
            input: {
              sx: {
                cursor: 'pointer',
              },
            },
          }}
          sx={{
            marginBottom: '1rem',
            ...props.styles,
          }}
          onClick={() => setOpen(true)}
          onBlur={(event) => {
            field.onBlur();
            props.onBlur?.(event as React.FocusEvent<HTMLInputElement>);
          }}
        />
        {fieldState.error?.message && <FormHelperText>{fieldState.error.message}</FormHelperText>}
      </FormControl>
      <FilePickerDialog
        {...props}
        field={field}
        fieldState={fieldState}
        open={open}
        setOpen={setOpen}
      />
    </>
  );
}

function FilePickerDialog(props: DialogProps): JSX.Element {
  const [tempValue, setTempValue] = useState<FileValue>(
    (props.field.value as FileValue) ?? BLANK_FILE_VALUE
  );

  const handleClose = (reason: 'backdropClick' | 'escapeKeyDown' | 'submit' | 'cancel') => {
    if (reason === 'submit') props.field.onChange(tempValue);

    props.setOpen(false);
  };

  return (
    <Dialog
      open={props.open}
      onClose={(_, reason) => handleClose(reason)}
      scroll="paper"
      maxWidth="md"
      slotProps={{
        paper: {
          sx: {
            minWidth: '50vw',
            minHeight: '50vh',
          },
        },
      }}
    >
      <DialogTitle>File Picker</DialogTitle>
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
            overflowWrap: 'anywhere',
            textAlign: 'center',
          }}
        >
          <FileDisplayer file={tempValue} />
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
          <FileForm tempValue={tempValue} setTempValue={setTempValue} />
        </Box>
      </DialogContent>
      <DialogActions>
        <Button variant="outlined" onClick={() => setTempValue(BLANK_FILE_VALUE)}>
          Clear all
        </Button>
        <Button variant="outlined" onClick={() => handleClose('cancel')}>
          Cancel
        </Button>
        <Button
          variant="contained"
          onClick={() => handleClose('submit')}
          disabled={!tempValue.file_url || !tempValue.filename}
        >
          Save
        </Button>
      </DialogActions>
    </Dialog>
  );
}

function FileDisplayer({ file }: { file: FileValue }) {
  if (!file.file_url || !file.filename) {
    return <Typography color="text.secondary">No file selected</Typography>;
  }

  return (
    <>
      <Typography variant="h6">{file.filename}</Typography>
      <Typography color="text.secondary">{file.mime_type || 'Unknown file type'}</Typography>
      {file.size !== null && (
        <Typography color="text.secondary">{formatFileSize(file.size)}</Typography>
      )}
    </>
  );
}

function FileForm({
  tempValue,
  setTempValue,
}: {
  tempValue: FileValue;
  setTempValue: Dispatch<SetStateAction<FileValue>>;
}) {
  return (
    <>
      <TextField
        id="file-url-input"
        label="File URL"
        value={tempValue.file_url}
        type="url"
        fullWidth
        required
        onChange={(event: React.ChangeEvent<HTMLInputElement>) => {
          setTempValue((value) => ({ ...value, file_url: event.target.value }));
        }}
      />
      <TextField
        id="filename-input"
        label="Filename"
        value={tempValue.filename}
        fullWidth
        required
        onChange={(event: React.ChangeEvent<HTMLInputElement>) => {
          setTempValue((value) => ({ ...value, filename: event.target.value }));
        }}
      />
      <TextField
        id="mime-type-input"
        label="MIME Type"
        value={tempValue.mime_type ?? ''}
        fullWidth
        onChange={(event: React.ChangeEvent<HTMLInputElement>) => {
          setTempValue((value) => ({ ...value, mime_type: event.target.value || null }));
        }}
      />
      <TextField
        id="file-size-input"
        label="Size (bytes)"
        value={tempValue.size ?? ''}
        type="number"
        fullWidth
        slotProps={{
          htmlInput: {
            min: 0,
          },
        }}
        onChange={(event: React.ChangeEvent<HTMLInputElement>) => {
          const value = event.target.value;
          setTempValue((current) => ({
            ...current,
            size: value === '' ? null : Number(value),
          }));
        }}
      />
    </>
  );
}

function formatFileSize(size: number): string {
  if (size < 1024) return `${size} bytes`;

  const units = ['KB', 'MB', 'GB'];
  let value = size;
  let unitIndex = -1;

  while (value >= 1024 && unitIndex < units.length - 1) {
    value /= 1024;
    unitIndex += 1;
  }

  return `${value.toFixed(value >= 10 ? 0 : 1)} ${units[unitIndex]}`;
}
