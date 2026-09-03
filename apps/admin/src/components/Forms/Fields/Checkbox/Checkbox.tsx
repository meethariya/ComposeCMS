'use client';

import FieldProps from '@/types/Fields/FieldProps';
import MuiCheckbox from '@mui/material/Checkbox';
import FormHelperText from '@mui/material/FormHelperText';
import { useController, useFormContext } from 'react-hook-form';

export default function CheckboxField({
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
    <>
      <MuiCheckbox
        id={id}
        checked={!!field.value}
        onChange={(e) => field.onChange(e.target.checked)}
        disabled={disabled}
        sx={{ marginBottom: '1rem', ...styles }}
        onBlur={(e) => {
          field.onBlur();
          onBlur?.(e as React.FocusEvent<HTMLButtonElement>);
        }}
      />
      {fieldState.error?.message && (
        <FormHelperText error sx={{ marginBottom: '1rem' }}>
          {fieldState.error.message}
        </FormHelperText>
      )}
    </>
  );
}
