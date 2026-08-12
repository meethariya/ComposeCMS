'use client';

import FieldProps from '@/types/Fields/FieldProps';
import TextField from '@mui/material/TextField';
import { useController, useFormContext } from 'react-hook-form';

function fieldTypeCaster(value: unknown): number | null {
  if (value === undefined || value === null) return null;

  if (typeof value === 'number') return value;

  if (typeof value === 'string' || typeof value === 'bigint') {
    const number = Number(value);
    if (isNaN(number)) return null;

    return number;
  }

  return null;
}

export default function NumberInput({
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
    <TextField
      {...field}
      value={field.value ?? ''}
      onChange={(e) => field.onChange(e.target.value === '' ? null : Number(e.target.value))}
      sx={{ marginBottom: '1rem', ...styles }}
      label={label}
      disabled={disabled}
      error={!!fieldState.error}
      helperText={fieldState.error?.message}
      fullWidth
      type="number"
    />
  );
}
