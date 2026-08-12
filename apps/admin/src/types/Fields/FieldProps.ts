import type { SxProps, Theme } from '@mui/material/styles';
import type { RegisterOptions } from 'react-hook-form';

type FieldProps = {
  name: string;
  label: string;
  disabled?: boolean;
  rules?: RegisterOptions;
  styles?: SxProps<Theme>;
  isShared: boolean;
  isUnversioned: boolean;
  description: string | null;
  defaultValue?: unknown;
};

export default FieldProps;
