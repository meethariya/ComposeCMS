import type { SxProps, Theme } from '@mui/material/styles';
import type { RegisterOptions } from 'react-hook-form';

type FieldProps = {
  id?: string;
  name: string;
  disabled?: boolean;
  rules?: RegisterOptions;
  styles?: SxProps<Theme>;
  onBlur?: (event?: React.FocusEvent<HTMLElement>) => void;
};

export default FieldProps;
