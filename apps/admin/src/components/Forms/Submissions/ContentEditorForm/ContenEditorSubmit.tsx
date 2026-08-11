import { Button } from '@mui/material';
import { FieldValues, useFormContext } from 'react-hook-form';

export default function ContentEditorSubmit() {
  const formMethods = useFormContext();

  function submit() {
    if (formMethods && typeof formMethods.handleSubmit === 'function') {
      formMethods.handleSubmit((values) => submitHandler(values))();
    } else {
      submitHandler(undefined);
    }
  }

  async function submitHandler(values: FieldValues | undefined) {
    if (!values) {
      console.warn('RHF not initialized properly.');
      return;
    }

    Object.entries(values as Record<string, unknown>).forEach(([key, value]) => {
      console.log(`Key: ${key}        Value: ${value}`);
    });
  }

  return (
    <Button variant="contained" type="button" onClick={submit}>
      Submit
    </Button>
  );
}
