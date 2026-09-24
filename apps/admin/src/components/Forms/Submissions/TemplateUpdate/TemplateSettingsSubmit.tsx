import { useNodeContext } from '@/contexts/nodeContext';
import { UpdateNodeInput } from '@/graphql/mutations/nodeMutations.generated';
import {
  UpdateTemplateDocument,
  UpdateTemplateInput,
} from '@/graphql/mutations/templateMutations.generated';
import useSaveShortcut from '@/hooks/useSaveShortcut';
import { buildTemplateSettingsDefaultValues } from '@/utils/buildDefaultValues';
import { showError, showSuccess } from '@/utils/snackbar';
import { useMutation } from '@apollo/client/react';
import { Button } from '@mui/material';
import { useCallback } from 'react';
import { FieldValues, useFormContext, useFormState } from 'react-hook-form';

type NodeField = keyof UpdateNodeInput;

const FIELD_MAP = new Set<keyof NonNullable<UpdateTemplateInput['node']>>([
  'name',
  'displayName',
  'description',
  'sortOrder',
]);

function isNodeField(key: string): key is NodeField {
  return FIELD_MAP.has(key as NodeField);
}

const buildUpdateInput = (
  values: FieldValues,
  dirtyFields: ReturnType<typeof useFormState>['dirtyFields']
): UpdateTemplateInput => {
  const input: UpdateTemplateInput = {};

  Object.keys(dirtyFields).forEach((key) => {
    if (key === 'baseTemplates') {
      input.baseTemplates = values[key];
      return;
    }

    if (key === 'layoutId') {
      input.layoutId = values[key];
      return;
    }

    if (!isNodeField(key)) return;

    input.node ??= {};

    input.node[key] = values[key];
  });

  return input;
};

export default function TemplateSettingsSubmit() {
  const { node, setNode } = useNodeContext();

  const { control, handleSubmit, reset } = useFormContext();

  const [updateTemplateMutation, { loading }] = useMutation(UpdateTemplateDocument);

  const { isDirty, dirtyFields } = useFormState({
    control,
  });

  const updateTemplate = useCallback(
    async (values: FieldValues) => {
      if (!node || Object.keys(dirtyFields).length === 0) return;

      const input = buildUpdateInput(values, dirtyFields);

      try {
        const result = await updateTemplateMutation({
          variables: {
            id: values['templateId'],
            input,
          },
        });

        if (result.error) {
          showError(result.error);
          return;
        }

        const updatedTemplate = result.data?.updateTemplate;
        if (!updatedTemplate) return;

        const newDefaultValues = buildTemplateSettingsDefaultValues(updatedTemplate);
        reset(newDefaultValues, {
          keepDefaultValues: false,
          keepDirty: false,
          keepDirtyValues: false,
        });
        setNode(updatedTemplate.node);
        showSuccess(`${node.displayName} updated`);
      } catch (error) {
        showError(error);
      }
    },
    [dirtyFields, node, reset, setNode, updateTemplateMutation]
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
