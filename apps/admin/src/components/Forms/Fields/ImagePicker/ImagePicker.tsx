import FieldProps from '@/types/Fields/FieldProps';
import ImageValue from '@/types/Fields/Image';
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
  OutlinedInput,
  Radio,
  RadioGroup,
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

const BLANK_IMAGE_VALUE: ImageValue = {
  alt: '',
  height: null,
  image_base64: null,
  image_url: null,
  ratio: null,
  source: 'url',
  width: null,
};

export default function ImagePicker(props: FieldProps) {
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
          value={field.value ? field.value.alt : ''}
          placeholder="Select image"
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
          onBlur={(e) => {
            field.onBlur();
            props.onBlur?.(e as React.FocusEvent<HTMLInputElement>);
          }}
        />
        {fieldState.error?.message && <FormHelperText>{fieldState.error.message}</FormHelperText>}
      </FormControl>
      <ImagePickerDialog
        {...props}
        field={field}
        fieldState={fieldState}
        open={open}
        setOpen={setOpen}
      />
    </>
  );
}

function ImagePickerDialog(props: DialogProps): JSX.Element {
  const [tempValue, setTempValue] = useState<ImageValue>(
    (props.field.value as ImageValue) ?? BLANK_IMAGE_VALUE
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
      <DialogTitle>Image Picker</DialogTitle>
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
            justifyContent: 'center',
            alignItems: 'center',
          }}
        >
          <ImageDisplayer image={tempValue} />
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
          <ImageForm tempValue={tempValue} setTempValue={setTempValue} />
        </Box>
      </DialogContent>
      <DialogActions>
        <Button variant="outlined" onClick={() => setTempValue(BLANK_IMAGE_VALUE)}>
          Clear all
        </Button>
        <Button variant="outlined" onClick={() => handleClose('cancel')}>
          Cancel
        </Button>
        <Button
          variant="contained"
          onClick={() => handleClose('submit')}
          disabled={
            !tempValue.alt ||
            (tempValue.source === 'base64' && !tempValue.image_base64) ||
            (tempValue.source === 'url' && !tempValue.image_url)
          }
        >
          Save
        </Button>
      </DialogActions>
    </Dialog>
  );
}

function ImageDisplayer({ image }: { image: ImageValue }) {
  if (!image) {
    return <Typography color="text.secondary">No image selected</Typography>;
  }

  const source = image.source === 'base64' ? image.image_base64 : image.image_url;

  if (!source) {
    return <Typography color="text.secondary">Image preview unavailable</Typography>;
  }

  return (
    <Box
      component="img"
      src={source}
      alt={image.alt}
      sx={{
        display: 'block',
        maxWidth: '100%',
        maxHeight: '40vh',
        width: image.width ?? 'auto',
        height: image.height ?? 'auto',
        objectFit: 'contain',
      }}
    />
  );
}

function ImageForm({
  tempValue,
  setTempValue,
}: {
  tempValue: ImageValue;
  setTempValue: Dispatch<SetStateAction<ImageValue>>;
}) {
  const setDimensionsFromURL = (url: string) => {
    const img = new Image();
    img.src = url;
    img.onload = () => {
      const rawRatio = img.width / img.height;
      const standardRatio = Math.round(rawRatio * 10) / 10;
      setTempValue((v) => ({
        ...v,
        width: img.width,
        height: img.height,
        ratio: standardRatio,
      }));
    };
  };

  return (
    <>
      <FormControl className="Source">
        <FormLabel id="source-picker-label">Source</FormLabel>
        <RadioGroup
          row
          aria-labelledby="source-picker-label"
          name="source-picker-group"
          value={tempValue.source}
          onChange={(e, value) => {
            setTempValue((v) => ({ ...v, source: value as 'url' | 'base64' }));
          }}
        >
          <FormControlLabel value="url" control={<Radio />} label="URL" />
          <FormControlLabel value="base64" control={<Radio />} label="Base64" />
        </RadioGroup>
      </FormControl>
      {tempValue.source === 'url' && (
        <TextField
          id="url-input"
          label="Image URL"
          value={tempValue.image_url ?? ''}
          type="url"
          fullWidth
          required
          onChange={(event: React.ChangeEvent<HTMLInputElement>) => {
            const value = event.target.value;
            setTempValue((v) => {
              setDimensionsFromURL(value);
              return {
                ...v,
                image_url: value,
                image_base64: value && value.trim().length ? null : tempValue.image_base64,
              };
            });
          }}
        />
      )}
      {tempValue.source === 'base64' && <Base64ImagePicker setTempValue={setTempValue} />}

      <TextField
        id="alt-input"
        label="Alt Text"
        value={tempValue.alt}
        fullWidth
        onChange={(event: React.ChangeEvent<HTMLInputElement>) => {
          setTempValue((v) => ({ ...v, alt: event.target.value }));
        }}
        required
      />
      <Box sx={{ display: 'flex', flexDirection: 'row', gap: '0.5rem', width: '100%' }}>
        <TextField
          id="width-input"
          label="Width"
          value={tempValue.width ?? ''}
          type="number"
          slotProps={{
            htmlInput: {
              min: 0,
            },
          }}
          fullWidth
          onChange={(event: React.ChangeEvent<HTMLInputElement>) => {
            const value = parseInt(event.target.value) || null;
            if (value !== null && tempValue.height !== null) {
              let newRatio = value / tempValue.height;
              newRatio = Math.round(newRatio * 10) / 10;
              setTempValue((v) => ({ ...v, width: value, ratio: newRatio }));
            } else {
              setTempValue((v) => ({ ...v, width: value }));
            }
          }}
        />
        <TextField
          id="height-input"
          label="Height"
          value={tempValue.height ?? ''}
          type="number"
          slotProps={{
            htmlInput: {
              min: 0,
            },
          }}
          fullWidth
          onChange={(event: React.ChangeEvent<HTMLInputElement>) => {
            const value = parseInt(event.target.value) || null;
            if (value !== null && tempValue.width !== null) {
              let newRatio = tempValue.width / value;
              newRatio = Math.round(newRatio * 10) / 10;
              setTempValue((v) => ({ ...v, height: value, ratio: newRatio }));
            } else {
              setTempValue((v) => ({ ...v, height: value }));
            }
          }}
        />
        <TextField
          id="ratio-input"
          label="Ratio"
          value={tempValue.ratio ?? ''}
          type="number"
          slotProps={{
            htmlInput: {
              min: 0,
              step: 0.1,
            },
          }}
          fullWidth
          onChange={(event: React.ChangeEvent<HTMLInputElement>) => {
            const value = parseFloat(event.target.value) || null;
            if (value !== null && tempValue.width !== null) {
              let newHeight = Math.round(tempValue.width / value);
              newHeight = Math.round(newHeight * 10) / 10;
              setTempValue((v) => ({ ...v, height: newHeight, ratio: value }));
            } else {
              setTempValue((v) => ({ ...v, ratio: value }));
            }
            setTempValue((v) => ({ ...v, ratio: value }));
          }}
        />
      </Box>
    </>
  );
}

function Base64ImagePicker({
  setTempValue,
}: {
  setTempValue: Dispatch<SetStateAction<ImageValue>>;
}): JSX.Element {
  const handleFileChange = (event: React.ChangeEvent<HTMLInputElement>) => {
    const file = event.target.files?.[0];
    if (!file) return;

    const reader = new FileReader();
    reader.onload = () => {
      if (typeof reader.result !== 'string') return;

      const image = new Image();
      image.onload = () => {
        const ratio = Math.ceil((image.width / image.height) * 10) / 10;
        setTempValue((value) => ({
          ...value,
          alt: file.name,
          image_base64: reader.result as string,
          image_url: null,
          width: image.width,
          height: image.height,
          ratio,
        }));
      };
      image.src = reader.result;
    };
    reader.readAsDataURL(file);
  };

  return (
    <Button component="label" variant="outlined">
      Select image
      <input hidden accept="image/*" type="file" onChange={handleFileChange} />
    </Button>
  );
}
