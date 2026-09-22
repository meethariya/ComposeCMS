import { NodeDataType, useNodeContext } from '@/contexts/nodeContext';
import {
  UpdatePlaceholderDocument,
  UpdatePlaceholderInput,
} from '@/graphql/mutations/placeholderMutation.generated';
import useSaveShortcut from '@/hooks/useSaveShortcut';
import { buildPlaceholderDefaultValues } from '@/utils/buildDefaultValues';
import { showError, showSuccess } from '@/utils/snackbar';
import { useMutation } from '@apollo/client/react';
import { Button } from '@mui/material';
import { useCallback } from 'react';
import { FieldValues, useFormContext, useFormState } from 'react-hook-form';

const PLACEHOLDER_NODE_FIELDS = ['name', 'displayName', 'description', 'sortOrder'] as const;

const buildUpdateInput = (
  values: FieldValues,
  dirtyFields: ReturnType<typeof useFormState>['dirtyFields']
): UpdatePlaceholderInput => {
  const input: UpdatePlaceholderInput = {};

  Object.keys(dirtyFields).forEach((key) => {
    if (PLACEHOLDER_NODE_FIELDS.includes(key as (typeof PLACEHOLDER_NODE_FIELDS)[number])) {
      input.node ??= {};
      input.node[key as (typeof PLACEHOLDER_NODE_FIELDS)[number]] = values[key];
      return;
    }

    if (key === 'key' || key === 'allowedRenderingIds') {
      input[key] = values[key];
    }
  });

  return input;
};

export default function PlaceholderUpdateSubmit() {
  const { node, setNode } = useNodeContext();
  const { control, handleSubmit, reset } = useFormContext();
  const [updatePlaceholderMutation, { loading }] = useMutation(UpdatePlaceholderDocument);
  const { isDirty, dirtyFields } = useFormState({ control });

  const updatePlaceholder = useCallback(
    async (values: FieldValues) => {
      if (!node || Object.keys(dirtyFields).length === 0) return;

      const input = buildUpdateInput(values, dirtyFields);

      try {
        const result = await updatePlaceholderMutation({
          variables: {
            input,
            nodeId: node.id,
          },
        });

        if (result.error) {
          showError(result.error);
          return;
        }

        const updatedPlaceholder = result.data?.updatePlaceholder;
        if (!updatedPlaceholder) return;

        reset(buildPlaceholderDefaultValues(updatedPlaceholder), {
          keepDefaultValues: false,
          keepDirty: false,
          keepDirtyValues: false,
        });

        setNode((oldNode) => {
          if (!oldNode) return undefined;

          const updatedNode: NodeDataType = {
            id: updatedPlaceholder.node.id,
            displayName: updatedPlaceholder.node.displayName,
            nodeType: updatedPlaceholder.node.nodeType,
            hasChildren: updatedPlaceholder.node.hasChildren,
            path: updatedPlaceholder.node.path,
            parentId: updatedPlaceholder.node.parentId,
          };

          return updatedNode;
        });
        showSuccess(`${node.displayName} updated`);
      } catch (error) {
        showError(error);
      }
    },
    [dirtyFields, node, reset, setNode, updatePlaceholderMutation]
  );

  const submit = handleSubmit(updatePlaceholder);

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
