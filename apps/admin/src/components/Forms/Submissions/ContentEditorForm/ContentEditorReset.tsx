import { Button } from '@mui/material';
import { useFormContext } from 'react-hook-form';

export default function ContentEditorReset() {
  const formMethods = useFormContext();

  function resetHandler() {
    if (formMethods && typeof formMethods.reset === 'function') {
      formMethods.reset();
    } else {
      console.warn('RHF not initialized properly.');
    }
  }

  return (
    <Button variant="outlined" type="button" onClick={resetHandler}>
      Reset
    </Button>
  );
}
