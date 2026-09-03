'use client';

import FieldProps from '@/types/Fields/FieldProps';
import FormControl from '@mui/material/FormControl';
import FormHelperText from '@mui/material/FormHelperText';
import MenuItem from '@mui/material/MenuItem';
import Select from '@mui/material/Select';
import { useController, useFormContext } from 'react-hook-form';

export type SelectOption = {
  label: string;
  value: string;
};

type SelectFieldProps = FieldProps & {
  options: SelectOption[];
};

export default function SelectField({
  id,
  name,
  disabled = false,
  rules,
  styles,
  options,
  onBlur,
}: SelectFieldProps) {
  const { control } = useFormContext();

  const { field, fieldState } = useController({
    name,
    control,
    rules,
  });

  function getLabel(value: string) {
    const option = options.find((o) => o.value === value);
    if (!option) return '';
    return option.label;
  }

  return (
    <FormControl fullWidth error={!!fieldState.error} disabled={disabled}>
      <Select
        {...field}
        id={id}
        value={field.value ?? ''}
        inputProps={{ 'aria-label': name }}
        size="small"
        sx={{ marginBottom: '1rem', ...styles }}
        title={getLabel(field.value ?? '')}
        MenuProps={{
          sx: {
            maxHeight: 300,
          },
        }}
        onBlur={(e) => {
          field.onBlur();
          onBlur?.(e as React.FocusEvent<HTMLInputElement>);
        }}
      >
        {options.map((option) => (
          <MenuItem key={option.value} value={option.value}>
            {option.label}
          </MenuItem>
        ))}
      </Select>
      {fieldState.error?.message && <FormHelperText>{fieldState.error.message}</FormHelperText>}
    </FormControl>
  );
}
