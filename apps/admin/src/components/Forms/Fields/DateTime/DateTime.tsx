'use client';

import FieldProps from '@/types/Fields/FieldProps';
import { AdapterDateFns } from '@mui/x-date-pickers/AdapterDateFns';
import { DateTimePicker } from '@mui/x-date-pickers/DateTimePicker';
import { LocalizationProvider } from '@mui/x-date-pickers/LocalizationProvider';
import { renderTimeViewClock } from '@mui/x-date-pickers/timeViewRenderers';
import { useController, useFormContext } from 'react-hook-form';

function fieldTypeCaster(value: unknown): Date | null {
  if (value === undefined || value === null) return null;

  if (value instanceof Date) return value;

  if (typeof value === 'string' || typeof value === 'number') {
    const date = new Date(value);
    if (isNaN(date.getTime())) return null;

    return date;
  }

  return null;
}

export default function DateTimeField({
  id,
  name,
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
