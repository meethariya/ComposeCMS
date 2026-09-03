'use client';

import FieldProps from '@/types/Fields/FieldProps';
import TextField from '@mui/material/TextField';
import { useController, useFormContext } from 'react-hook-form';

export default function NumberInput({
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
    <TextField
      {...field}
      id={id}
      value={field.value ?? ''}
      onChange={(e) => field.onChange(e.target.value === '' ? null : Number(e.target.value))}
      sx={{ marginBottom: '1rem', ...styles }}
      disabled={disabled}
      error={!!fieldState.error}
      helperText={fieldState.error?.message}
      fullWidth
      type="number"
      onBlur={(e) => {
        field.onBlur();
        onBlur?.(e as React.FocusEvent<HTMLInputElement>);
      }}
    />
  );
}
