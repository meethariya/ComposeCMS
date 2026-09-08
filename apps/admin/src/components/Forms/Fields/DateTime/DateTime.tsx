'use client';

import FieldProps from '@/types/Fields/FieldProps';
import { AdapterDateFns } from '@mui/x-date-pickers/AdapterDateFns';
import { DateTimePicker } from '@mui/x-date-pickers/DateTimePicker';
import { LocalizationProvider } from '@mui/x-date-pickers/LocalizationProvider';
import { renderTimeViewClock } from '@mui/x-date-pickers/timeViewRenderers';
import { useController, useFormContext } from 'react-hook-form';

export default function DateTimeField({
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
      <DateTimePicker
        value={field.value ?? null}
        onChange={(val) => field.onChange(val)}
        ampm={false}
        openTo="hours"
        format="yyyy-MM-dd:hh:mm:ss"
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
        viewRenderers={{
          hours: renderTimeViewClock,
          minutes: renderTimeViewClock,
          seconds: null,
        }}
      />
    </LocalizationProvider>
  );
}
