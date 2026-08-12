'use client';

import FieldProps from '@/types/Fields/FieldProps';
import MuiCheckbox from '@mui/material/Checkbox';
import FormControlLabel from '@mui/material/FormControlLabel';
import FormHelperText from '@mui/material/FormHelperText';
import { useController, useFormContext } from 'react-hook-form';

function fieldTypeCaster(value: unknown): boolean {
  if (value === undefined || value === null) return false;

  if (typeof value === 'boolean') return value;

  if (typeof value === 'string' || typeof value === 'bigint' || typeof value === 'number')
    return Boolean(value);

  return false;
}

export default function CheckboxField({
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
    <>
      <FormControlLabel
        control={
          <MuiCheckbox
            checked={!!field.value}
            onChange={(e) => field.onChange(e.target.checked)}
            disabled={disabled}
          />
        }
        label={label}
        sx={{ marginBottom: '1rem', ...styles }}
      />
      {fieldState.error?.message && (
        <FormHelperText error sx={{ marginBottom: '1rem' }}>
          {fieldState.error.message}
        </FormHelperText>
      )}
    </>
  );
}
