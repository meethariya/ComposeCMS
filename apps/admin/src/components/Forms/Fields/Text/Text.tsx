'use client';

import FieldProps from '@/types/Fields/FieldProps';
import MuiTextField from '@mui/material/TextField';
import { useController, useFormContext } from 'react-hook-form';

function fieldTypeCaster(value: unknown): string | null {
  if (value === undefined || value === null) return null;

  if (typeof value === 'string') return value;

  if (typeof value === 'number' || typeof value === 'bigint') return String(value);

  if (typeof value === 'object') return JSON.stringify(value, undefined, 4);

  return null;
}

export default function TextField({
  name,
  label,
  defaultValue,
  disabled = false,
  rules,
  styles,
}: FieldProps) {
  const { control } = useFormContext();

  const value = fieldTypeCaster(defaultValue);

  const { field, fieldState } = useController({
    name,
    control,
    ...(value !== null ? { defaultValue: value } : {}),
    rules,
  });

  return (
    <MuiTextField
      {...field}
      sx={{
        marginBottom: '1rem',
        ...styles,
      }}
      label={label}
      disabled={disabled}
      error={!!fieldState.error}
      helperText={fieldState.error?.message}
      fullWidth
    />
  );
}
