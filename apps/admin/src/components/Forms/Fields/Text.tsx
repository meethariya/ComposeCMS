'use client';

import { SxProps, Theme } from '@mui/material/styles';
import TextField from '@mui/material/TextField';
import { useController, useFormContext, type RegisterOptions } from 'react-hook-form';

interface TextInputProps {
  name: string;
  label: string;
  defaultValue?: string;
  disabled?: boolean;
  rules?: RegisterOptions;
  styles?: SxProps<Theme>;
}

export default function TextInput({
  name,
  label,
  defaultValue = '',
  disabled = false,
  rules,
  styles,
}: TextInputProps) {
  const { control } = useFormContext();

  const { field, fieldState } = useController({
    name,
    control,
    defaultValue,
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
    />
  );
}
