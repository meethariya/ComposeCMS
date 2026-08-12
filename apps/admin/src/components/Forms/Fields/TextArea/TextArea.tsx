'use client';

import FieldProps from '@/types/Fields/FieldProps';
import TextField from '@mui/material/TextField';
import { useController, useFormContext } from 'react-hook-form';

type TextAreaProps = FieldProps & { rows?: number };

function fieldTypeCaster(value: unknown): string | null {
  if (value === undefined || value === null) return null;

  if (typeof value === 'string') return value;

  if (typeof value === 'number' || typeof value === 'bigint') return String(value);

  if (typeof value === 'object') return JSON.stringify(value, undefined, 4);

  return null;
}

export default function TextArea({
  name,
  label,
  defaultValue,
  disabled = false,
  rows = 4,
  rules,
  styles,
}: TextAreaProps) {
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
      sx={{
        marginBottom: '1rem',
        ...styles,
      }}
      label={label}
      disabled={disabled}
      error={!!fieldState.error}
      helperText={fieldState.error?.message}
      fullWidth
      multiline
      rows={rows}
    />
  );
}
