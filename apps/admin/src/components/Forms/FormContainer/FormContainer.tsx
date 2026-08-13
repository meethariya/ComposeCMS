'use client';

import { Box, SxProps, Theme } from '@mui/material';
import { ReactNode } from 'react';
import { FormProvider, useForm } from 'react-hook-form';

type Props = {
  children: ReactNode;
  styles?: SxProps<Theme>;
  defaultValues?: Record<string, unknown>;
};

export default function FormContainer({ children, styles, defaultValues }: Props) {
  const methods = useForm({
    mode: 'onChange',
    defaultValues,
  });

  return (
    <FormProvider {...methods}>
      <Box
        component={'form'}
        className="form-container"
        sx={{
          width: '100%',
          height: '100%',
          ...styles,
        }}
      >
        {children}
      </Box>
    </FormProvider>
  );
}
