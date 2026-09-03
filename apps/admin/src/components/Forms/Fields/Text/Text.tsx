'use client';

import FieldProps from '@/types/Fields/FieldProps';
import MuiTextField from '@mui/material/TextField';
import { useController, useFormContext } from 'react-hook-form';

export default function TextField({
  id,
  name,
  disabled = false,
  rules,
  styles,
  onBlur,
}: FieldProps) {
  const { control } = useFormContext();

  const { field, fieldState } = useController({
    name,
    control,
    rules,
  });

  return (
    <MuiTextField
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
      onBlur={(e) => {
        field.onBlur();
        onBlur?.(e as React.FocusEvent<HTMLInputElement>);
      }}
    />
  );
}
