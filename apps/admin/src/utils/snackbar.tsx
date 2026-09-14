import {
  CombinedGraphQLErrors,
  CombinedProtocolErrors,
  LocalStateError,
  ServerError,
  ServerParseError,
  UnconventionalError,
} from '@apollo/client';
import Typography from '@mui/material/Typography';
import { enqueueSnackbar, OptionsObject } from 'notistack';

export const showSuccess = (message: string, options?: OptionsObject<'success'> | undefined) =>
  enqueueSnackbar(<Typography variant="body2">{message}</Typography>, {
    variant: 'success',
    ...options,
  });

export const showError = (error: unknown, options?: OptionsObject<'error'> | undefined) => {
  const message = handleError(error);

  enqueueSnackbar(<Typography variant="body2">{message}</Typography>, {
    variant: 'error',
    ...options,
  });
};

export const showWarning = (error: unknown, options?: OptionsObject<'warning'> | undefined) => {
  const message = handleError(error);

  enqueueSnackbar(<Typography variant="body2">{message}</Typography>, {
    variant: 'warning',
    ...options,
  });
};

export const showInfo = (message: string, options?: OptionsObject<'info'> | undefined) =>
  enqueueSnackbar(<Typography variant="body2">{message}</Typography>, {
    variant: 'info',
    ...options,
  });

function handleError(error: unknown): string {
  if (CombinedGraphQLErrors.is(error)) {
    // Handle GraphQL errors
    console.warn(error.errors[0]);
    return error.message;
  } else if (CombinedProtocolErrors.is(error)) {
    // Handle multipart subscription protocol errors
    console.warn(error);
    return error.message;
  } else if (LocalStateError.is(error)) {
    // Handle errors thrown by the `LocalState` class
    console.warn(error);
    return error.message;
  } else if (ServerError.is(error)) {
    // Handle server HTTP errors
    console.warn(error);
    return error.message;
  } else if (ServerParseError.is(error)) {
    // Handle JSON parse errors
    console.warn(error);
    return error.message;
  } else if (UnconventionalError.is(error)) {
    // Handle errors thrown by irregular types
    console.warn(error);
    return error.message;
  } else if (typeof error === 'string') {
    console.warn(error);
    return error;
  } else if (
    typeof error === 'object' &&
    error !== null &&
    'message' in error &&
    typeof error.message === 'string'
  ) {
    console.warn(error);
    return error.message;
  } else {
    console.warn(error);
    return 'Unexpected error';
  }
}
