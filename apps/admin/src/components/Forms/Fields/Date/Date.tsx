'use client';

import FieldProps from '@/types/Fields/FieldProps';
import { AdapterDateFns } from '@mui/x-date-pickers/AdapterDateFns';
import { DatePicker } from '@mui/x-date-pickers/DatePicker';
import { LocalizationProvider } from '@mui/x-date-pickers/LocalizationProvider';
import { useController, useFormContext } from 'react-hook-form';

export default function DateField({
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
    <LocalizationProvider dateAdapter={AdapterDateFns}>
      <DatePicker
        value={field.value ?? null}
        onChange={(val) => field.onChange(val)}
        format="yyyy-MM-dd"
        slotProps={{
          textField: {
            id: id,
            sx: { marginBottom: '1rem', ...styles },
            disabled,
            error: !!fieldState.error,
            helperText: fieldState.error?.message,
            fullWidth: true,
            size: 'small',
            onBlur: (e) => {
              field.onBlur();
              onBlur?.(e as React.FocusEvent<HTMLElement>);
            },
          },
        }}
        onAccept={() => field.onBlur?.()}
      />
    </LocalizationProvider>
  );
}
