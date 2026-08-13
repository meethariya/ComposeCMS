import { useItemContext } from '@/contexts/itemContext';
import { Button } from '@mui/material';
import { useFormContext, useFormState } from 'react-hook-form';

export default function ContentEditorReset() {
  const { loading } = useItemContext();
  const { control, reset } = useFormContext();

  const { isDirty } = useFormState({
    control,
  });

  return (
    <Button
      variant="outlined"
      type="button"
      onClick={reset}
      disabled={!isDirty || loading}
      className="reset-button"
    >
      Reset
    </Button>
  );
}
