import CancelOutlinedIcon from '@mui/icons-material/CancelOutlined';
import CheckCircleOutlinedIcon from '@mui/icons-material/CheckCircleOutlined';
import ErrorOutlineOutlinedIcon from '@mui/icons-material/ErrorOutlineOutlined';
import InfoOutlinedIcon from '@mui/icons-material/InfoOutlined';
import WarningAmberOutlinedIcon from '@mui/icons-material/WarningAmberOutlined';
import IconButton from '@mui/material/IconButton';
import { closeSnackbar, SnackbarProvider } from 'notistack';
export default function ComposeSnackbarProvider({ children }: { children: React.ReactNode }) {
  return (
    <SnackbarProvider
      maxSnack={3}
      autoHideDuration={4000}
      anchorOrigin={{
        vertical: 'bottom',
        horizontal: 'right',
      }}
      iconVariant={{
        error: <ErrorOutlineOutlinedIcon fontSize="small" sx={{ marginRight: '0.25rem' }} />,
        info: <InfoOutlinedIcon fontSize="small" sx={{ marginRight: '0.25rem' }} />,
        success: <CheckCircleOutlinedIcon fontSize="small" sx={{ marginRight: '0.25rem' }} />,
        warning: <WarningAmberOutlinedIcon fontSize="small" sx={{ marginRight: '0.25rem' }} />,
        default: <InfoOutlinedIcon fontSize="small" sx={{ marginRight: '0.25rem' }} />,
      }}
      action={(snackbarId) => (
        <IconButton onClick={() => closeSnackbar(snackbarId)}>
          <CancelOutlinedIcon fontSize="small" />
        </IconButton>
      )}
      dense
      preventDuplicate
    >
      {children}
    </SnackbarProvider>
  );
}
