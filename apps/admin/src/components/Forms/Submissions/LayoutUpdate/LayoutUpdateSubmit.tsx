import { NodeDataType, useNodeContext } from '@/contexts/nodeContext';
import {
  UpdateLayoutDocument,
  UpdateLayoutInput,
} from '@/graphql/mutations/layoutMutations.generated';
import useSaveShortcut from '@/hooks/useSaveShortcut';
import { buildLayoutDefaultValues } from '@/utils/buildDefaultValues';
import { showError, showSuccess } from '@/utils/snackbar';
import { useMutation } from '@apollo/client/react';
import { Button } from '@mui/material';
import { useCallback } from 'react';
import { FieldValues, useFormContext, useFormState } from 'react-hook-form';

const LAYOUT_NODE_FIELDS = ['name', 'displayName', 'description', 'sortOrder'] as const;

const buildUpdateInput = (
  values: FieldValues,
  dirtyFields: ReturnType<typeof useFormState>['dirtyFields']
): UpdateLayoutInput => {
  const input: UpdateLayoutInput = {};
  Object.keys(dirtyFields).forEach((key) => {
    if (LAYOUT_NODE_FIELDS.includes(key as (typeof LAYOUT_NODE_FIELDS)[number])) {
      input.node ??= {};
      input.node[key as (typeof LAYOUT_NODE_FIELDS)[number]] = values[key];
      return;
    }
    if (key === 'placeholderIds') input.placeholderIds = values[key];
  });
  return input;
};

export default function LayoutUpdateSubmit() {
  const { node, setNode } = useNodeContext();
  const { control, handleSubmit, reset } = useFormContext();
  const [updateLayoutMutation, { loading }] = useMutation(UpdateLayoutDocument);
  const { isDirty, dirtyFields } = useFormState({ control });

  const updateLayout = useCallback(
    async (values: FieldValues) => {
      if (!node || Object.keys(dirtyFields).length === 0) return;
      try {
        const result = await updateLayoutMutation({
          variables: { input: buildUpdateInput(values, dirtyFields), nodeId: node.id },
        });
        if (result.error) {
          showError(result.error);
          return;
        }
        const updatedLayout = result.data?.updateLayout;
        if (!updatedLayout) return;
        reset(buildLayoutDefaultValues(updatedLayout), {
          keepDefaultValues: false,
          keepDirty: false,
          keepDirtyValues: false,
        });
        setNode((oldNode) => {
          if (!oldNode) return undefined;
          const updatedNode: NodeDataType = {
            id: updatedLayout.node.id,
            displayName: updatedLayout.node.displayName,
            nodeType: updatedLayout.node.nodeType,
            hasChildren: updatedLayout.node.hasChildren,
            path: updatedLayout.node.path,
            parentId: updatedLayout.node.parentId,
          };
          return updatedNode;
        });
        showSuccess(`${node.displayName} updated`);
      } catch (error) {
        showError(error);
      }
    },
    [dirtyFields, node, reset, setNode, updateLayoutMutation]
  );

  const submit = handleSubmit(updateLayout);
  useSaveShortcut(submit, { enabled: isDirty && !loading });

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
