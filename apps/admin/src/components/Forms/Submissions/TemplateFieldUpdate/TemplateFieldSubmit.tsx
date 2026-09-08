import { NodeDataType, useNodeContext } from '@/contexts/nodeContext';
import {
  UpdateNodeInput,
  UpdateTemplateFieldDocument,
  UpdateTemplateFieldInput,
} from '@/graphql/mutations/templateMutations.generated';
import useSaveShortcut from '@/hooks/useSaveShortcut';
import { buildTemplateFieldDefaultValues } from '@/utils/buildDefaultValues';
import { ErrorLike } from '@apollo/client';
import { useMutation } from '@apollo/client/react';
import { Button } from '@mui/material';
import { useCallback } from 'react';
import { FieldValues, useFormContext, useFormState } from 'react-hook-form';

const TEMPLATE_FIELD_NODE_KEYS = ['name', 'displayName', 'description', 'sortOrder'] as const;

const buildUpdateInput = (
  values: FieldValues,
  dirtyFields: ReturnType<typeof useFormState>['dirtyFields']
): UpdateTemplateFieldInput => {
  const input: UpdateTemplateFieldInput = {};
  const nodeInput: UpdateNodeInput = {};

  for (const key of Object.keys(dirtyFields)) {
    if (TEMPLATE_FIELD_NODE_KEYS.includes(key as (typeof TEMPLATE_FIELD_NODE_KEYS)[number])) {
      nodeInput[key as keyof UpdateNodeInput] = values[key];
      continue;
    }

    const fieldKey = key as keyof UpdateTemplateFieldInput;
    input[fieldKey] = values[key];
  }

  if (Object.keys(nodeInput).length > 0) {
    input.node = nodeInput;
  }

  input.id = values['id'];

  return input;
};

export default function NodeEditorSubmit() {
  const { node, setNode } = useNodeContext();

  const { control, handleSubmit, reset, getValues } = useFormContext();

  const [updateTemplateFieldMutation, { loading }] = useMutation(UpdateTemplateFieldDocument);

  const { isDirty, dirtyFields } = useFormState({
    control,
  });

  const updateNode = useCallback(
    async (values: FieldValues) => {
      if (!node || Object.keys(dirtyFields).length === 0) return;

      const input = buildUpdateInput(values, dirtyFields);

      try {
        const result = await updateTemplateFieldMutation({
          variables: {
            input,
          },
        });

        if (result.error) {
          console.warn(result.error);
          return;
        }

        const updatedField = result.data?.updateTemplateField;
        if (!updatedField) return;

        const newDefaultValues = buildTemplateFieldDefaultValues(updatedField);
        reset(newDefaultValues, {
          keepDefaultValues: false,
          keepDirty: false,
          keepDirtyValues: false,
        });

        setNode((oldNode) => {
          if (!oldNode) return undefined;

          const newNode: NodeDataType = {
            id: updatedField.node.id,
            displayName: updatedField.node.displayName,
            nodeType: oldNode.nodeType,
            hasChildren: oldNode.hasChildren,
            path: updatedField.node.path,
          };

          return newNode;
        });
      } catch (error) {
        console.warn(error as ErrorLike);
      }
    },
    [dirtyFields, node, reset, setNode, updateTemplateFieldMutation]
  );

  const submit = handleSubmit(updateNode);

  useSaveShortcut(submit, {
    enabled: isDirty && !loading,
  });

  return (
    <>
      <Button variant="contained" type="button" onClick={submit} disabled={!isDirty || loading}>
        {loading ? 'Saving...' : 'Save'}
      </Button>
      <Button
        variant="outlined"
        type="button"
        onClick={() => {
          let vals = getValues();

          console.log({ vals });
          reset();
          vals = getValues();
          console.log({ vals });
        }}
        disabled={!isDirty || loading}
      >
        Reset
      </Button>
    </>
  );
}
