import { useNodeContext } from '@/contexts/nodeContext';
import { UpdateNodeDocument, UpdateNodeInput } from '@/graphql/mutations/nodeMutations.generated';
import { NodePropertiesFragment } from '@/graphql/queries/nodes.generated';
import useSaveShortcut from '@/hooks/useSaveShortcut';
import { buildNodeDefaultValues } from '@/utils/buildDefaultValues';
import { ErrorLike } from '@apollo/client';
import { useMutation } from '@apollo/client/react';
import { Button } from '@mui/material';
import { useCallback } from 'react';
import { FieldValues, useFormContext, useFormState } from 'react-hook-form';

const NODE_FIELD_MAP: Record<string, keyof UpdateNodeInput> = {
  item_name: 'name',
  item_display_name: 'displayName',
  item_description: 'description',
  item_sort_order: 'sortOrder',
};

const buildUpdateInput = (
  values: FieldValues,
  dirtyFields: ReturnType<typeof useFormState>['dirtyFields']
): UpdateNodeInput => {
  const input: UpdateNodeInput = {};

  Object.keys(dirtyFields).forEach((key) => {
    const itemProperty = NODE_FIELD_MAP[key];

    if (itemProperty) {
      input[itemProperty] = values[key];
    }
  });

  return input;
};

export default function NodeEditorSubmit() {
  const { node, setNode } = useNodeContext();

  const { control, handleSubmit, reset } = useFormContext();

  const [updateNodeMutation, { loading }] = useMutation(UpdateNodeDocument);

  const { isDirty, dirtyFields } = useFormState({
    control,
  });

  const updateNode = useCallback(
    async (values: FieldValues) => {
      if (!node || Object.keys(dirtyFields).length === 0) return;

      const input = buildUpdateInput(values, dirtyFields);

      try {
        const result = await updateNodeMutation({
          variables: {
            id: node.id,
            input,
          },
        });

        if (result.error) {
          console.warn(result.error);
          return;
        }

        const updatedNode = result.data?.updateNode;
        if (!updatedNode) return;

        const newDefaultValues = buildNodeDefaultValues(updatedNode);
        reset(newDefaultValues, {
          keepDefaultValues: false,
          keepDirty: false,
          keepDirtyValues: false,
        });

        setNode((oldNode) => {
          if (!oldNode) return undefined;

          const newNode: NodePropertiesFragment = {
            __typename: updatedNode.__typename,
            id: updatedNode.id,
            displayName: updatedNode.displayName,
            nodeType: oldNode.nodeType,
            hasChildren: oldNode.hasChildren,
            path: updatedNode.path,
          };

          return newNode;
        });
      } catch (error) {
        console.warn(error as ErrorLike);
      }
    },
    [dirtyFields, node, reset, setNode, updateNodeMutation]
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
      <Button variant="outlined" type="button" onClick={reset} disabled={!isDirty || loading}>
        Reset
      </Button>
    </>
  );
}
