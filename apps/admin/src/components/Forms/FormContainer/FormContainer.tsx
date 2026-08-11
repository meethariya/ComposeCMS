'use client';

import { Box, SxProps, Theme } from '@mui/material';
import { ReactNode } from 'react';
import { FormProvider, useForm } from 'react-hook-form';

type Props = {
  children: ReactNode;
  styles?: SxProps<Theme>;
};

export default function FormContainer({ children, styles }: Props) {
  const methods = useForm();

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
