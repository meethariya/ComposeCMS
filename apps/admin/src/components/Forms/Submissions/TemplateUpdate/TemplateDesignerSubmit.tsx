import { useDesignerContext } from '@/contexts/designerContext';
import {
  TemplateDesignerDocument,
  TemplateDesignerInput,
} from '@/graphql/mutations/templateMutations.generated';
import useSaveShortcut from '@/hooks/useSaveShortcut';
import {
  buildTemplateDesignerDefaultValues,
  TemplateDesignerForm,
} from '@/utils/buildDefaultValues';
import { showError, showSuccess } from '@/utils/snackbar';
import { useMutation } from '@apollo/client/react';
import { Button } from '@mui/material';
import { useCallback } from 'react';
import { FieldValues, useFormContext, useFormState } from 'react-hook-form';

const buildDesignerInput = (values: TemplateDesignerForm): TemplateDesignerInput => {
  return {
    templateId: values.templateId,
    groups: values.groups
      .filter((group) => group.name.trim()) // remove group if name is empty
      .map((group) => ({
        id: group.id,
        name: group.name,
        fields: group.fields
          .filter((field) => field.name.trim()) // remove field is name is empty
          .map((field) => ({
            id: field.id,
            fieldTypeId: field.type,
            name: field.name,
            source: field.source,
            isShared: field.isShared,
            isUnversioned: field.isUnversioned,
          })),
      })),
  };
};

export default function TemplateDesignerSubmit() {
  const { options } = useDesignerContext();

  const { control, handleSubmit, reset } = useFormContext();

  const [templateDesignerDocument, { loading }] = useMutation(TemplateDesignerDocument);

  const { isDirty } = useFormState({
    control,
  });

  const updateTemplate = useCallback(
    async (values: FieldValues) => {
      const input = buildDesignerInput(values as TemplateDesignerForm);
      try {
        const result = await templateDesignerDocument({
          variables: {
            input,
          },
        });

        if (result.error) {
          showError(result.error);
          return;
        }

        const updatedTemplate = result.data?.templateDesigner;
        if (!updatedTemplate) return;

        const newDefaultValues = buildTemplateDesignerDefaultValues(
          options[0].value,
          updatedTemplate
        );
        reset(newDefaultValues, {
          keepDefaultValues: false,
          keepDirty: false,
          keepDirtyValues: false,
        });
        showSuccess(`Template updated`);
      } catch (error) {
        showError(error);
      }
    },
    [reset, templateDesignerDocument, options]
  );

  const submit = handleSubmit(updateTemplate);

  useSaveShortcut(submit, {
    enabled: isDirty && !loading,
  });

  return (
    <>
      <Button variant="contained" type="button" onClick={submit} disabled={!isDirty || loading}>
        {loading ? 'Saving...' : 'Save'}
      </Button>
      <Button variant="outlined" type="button" onClick={reset} disabled={!isDirty || loading}>
        Reset
      </Button>
    </>
  );
}
