'use client';

import { NodePickerTree } from '@/components/Forms/Fields/NodePicker/NodePicker';
import { GetMediaDocument } from '@/graphql/queries/media.generated';
import { NodeType } from '@/graphql/queries/nodes.generated';
import FieldProps from '@/types/Fields/FieldProps';
import ImageValue from '@/types/Fields/Image';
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
  OutlinedInput,
  Radio,
  RadioGroup,
  TextField,
  Typography,
} from '@mui/material';
import { CldImage } from 'next-cloudinary';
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
  media_id: null,
  image_url: null,
  alt: '',
};

const MEDIA_NODE_TYPES = new Set<NodeType>(['MEDIA']);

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
          onBlur={(event) => {
            field.onBlur();
            props.onBlur?.(event as React.FocusEvent<HTMLInputElement>);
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
          disabled={(!tempValue.media_id && !tempValue.image_url) || !tempValue.alt}
        >
          Save
        </Button>
      </DialogActions>
    </Dialog>
  );
}

function ImageDisplayer({ image }: { image: ImageValue }) {
  const { data, loading } = useQuery(GetMediaDocument, {
    variables: { nodeId: image.media_id ?? 'default-id' },
    skip: !image.media_id,
  });

  if (!image.media_id && !image.image_url) {
    return <Typography color="text.secondary">No image selected</Typography>;
  }

  if (image.media_id) {
    if (loading) return <Typography color="text.secondary">Loading image...</Typography>;

    if (!data?.media?.publicId) {
      return <Typography color="text.secondary">Image preview unavailable</Typography>;
    }

    return (
      <CldImage
        src={data.media.publicId}
        version={data.media.version}
        alt={image.alt}
        width={600}
        height={400}
        sizes="(max-width: 768px) 100vw, 50vw"
        style={{ maxWidth: '100%', maxHeight: '40vh', objectFit: 'contain' }}
      />
    );
  }

  if (!image.image_url) {
    return <Typography color="text.secondary">Image preview unavailable</Typography>;
  }

  return (
    <Box
      component="img"
      src={image.image_url}
      alt={image.alt}
      sx={{
        display: 'block',
        maxWidth: '100%',
        maxHeight: '40vh',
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
  const source = (process.env.NEXT_PUBLIC_DEFAULT_ROOT_PATH ?? '/root') + '/media';
  const [inputSource, setInputSource] = useState<'url' | 'media'>(
    tempValue.media_id ? 'media' : 'url'
  );

  return (
    <>
      <FormControl>
        <FormLabel id="image-source-label">Source</FormLabel>
        <RadioGroup
          row
          aria-labelledby="image-source-label"
          name="image-source"
          value={inputSource}
          onChange={(_, value) => {
            setInputSource(value as 'url' | 'media');
            setTempValue((currentValue) => ({
              ...currentValue,
              media_id: null,
              image_url: null,
            }));
          }}
        >
          <FormControlLabel value="url" control={<Radio />} label="URL" />
          <FormControlLabel value="media" control={<Radio />} label="Media node" />
        </RadioGroup>
      </FormControl>
      {inputSource === 'url' ? (
        <TextField
          id="image-url-input"
          label="Image URL"
          value={tempValue.image_url ?? ''}
          type="url"
          fullWidth
          onChange={(event) => {
            setTempValue((value) => ({
              ...value,
              media_id: null,
              image_url: event.target.value || null,
            }));
          }}
        />
      ) : (
        <Box sx={{ width: '100%', minHeight: '12rem', overflow: 'auto' }}>
          <FormLabel>Media</FormLabel>
          <NodePickerTree
            path={source}
            hasHierarchy={true}
            allowedNodeTypes={MEDIA_NODE_TYPES}
            onClick={(node, event) => {
              event.preventDefault();
              event.stopPropagation();
              setTempValue((value) => ({ ...value, media_id: node.id, image_url: null }));
            }}
          />
        </Box>
      )}
      <TextField
        id="alt-input"
        label="Alt Text"
        value={tempValue.alt}
        fullWidth
        required
        onChange={(event) => {
          setTempValue((value) => ({ ...value, alt: event.target.value }));
        }}
      />
    </>
  );
}
