'use client';

import FieldProps from '@/types/Fields/FieldProps';
import TextField from '@mui/material/TextField';
import { useController, useFormContext } from 'react-hook-form';

type TextAreaProps = FieldProps & { rows?: number };

export default function TextArea({
  id,
  name,
  disabled = false,
  rows = 4,
  rules,
  styles,
  onBlur,
}: TextAreaProps) {
  const { control } = useFormContext();

  const { field, fieldState } = useController({
    name,
    control,
    rules,
  });

  return (
    <TextField
      {...field}
      id={id}
      sx={{
        marginBottom: '1rem',
        ...styles,
      }}
      disabled={disabled}
      error={!!fieldState.error}
      helperText={fieldState.error?.message}
      fullWidth
      multiline
      rows={rows}
      onBlur={(e) => {
        field.onBlur();
        onBlur?.(e as React.FocusEvent<HTMLInputElement>);
      }}
    />
  );
}
