import { NodeDataType, useNodeContext } from '@/contexts/nodeContext';
import {
  UpdateRenderingDocument,
  UpdateRenderingInput,
} from '@/graphql/mutations/renderingMutations.generated';
import useSaveShortcut from '@/hooks/useSaveShortcut';
import { buildRenderingDefaultValues } from '@/utils/buildDefaultValues';
import { showError, showSuccess } from '@/utils/snackbar';
import { useMutation } from '@apollo/client/react';
import { Button } from '@mui/material';
import { useCallback } from 'react';
import { FieldValues, useFormContext, useFormState } from 'react-hook-form';

const RENDERING_NODE_FIELDS = ['name', 'displayName', 'description', 'sortOrder'] as const;

const buildUpdateInput = (
  values: FieldValues,
  dirtyFields: ReturnType<typeof useFormState>['dirtyFields']
): UpdateRenderingInput => {
  const input: UpdateRenderingInput = {};

  Object.keys(dirtyFields).forEach((key) => {
    if (RENDERING_NODE_FIELDS.includes(key as (typeof RENDERING_NODE_FIELDS)[number])) {
      input.node ??= {};
      input.node[key as (typeof RENDERING_NODE_FIELDS)[number]] = values[key];
      return;
    }

    if (
      key === 'componentName' ||
      key === 'datasourceTemplateId' ||
      key === 'parametersTemplateId' ||
      key === 'placeholderIds'
    ) {
      input[key] = values[key];
    }
  });

  return input;
};

export default function RenderingEditorSubmit() {
  const { node, setNode } = useNodeContext();
  const { control, handleSubmit, reset } = useFormContext();
  const [updateRenderingMutation, { loading }] = useMutation(UpdateRenderingDocument);
  const { isDirty, dirtyFields } = useFormState({ control });

  const updateRendering = useCallback(
    async (values: FieldValues) => {
      if (!node || Object.keys(dirtyFields).length === 0) return;

      const input = buildUpdateInput(values, dirtyFields);

      try {
        const result = await updateRenderingMutation({
          variables: {
            input: input,
            nodeId: node.id,
          },
        });

        if (result.error) {
          showError(result.error);
          return;
        }

        const updatedRendering = result.data?.updateRendering;
        if (!updatedRendering) return;

        reset(buildRenderingDefaultValues(updatedRendering), {
          keepDefaultValues: false,
          keepDirty: false,
          keepDirtyValues: false,
        });

        setNode((oldNode) => {
          if (!oldNode) return undefined;

          const updatedNode: NodeDataType = {
            id: updatedRendering.node.id,
            displayName: updatedRendering.node.displayName,
            nodeType: updatedRendering.node.nodeType,
            hasChildren: updatedRendering.node.hasChildren,
            path: updatedRendering.node.path,
            parentId: updatedRendering.node.parentId,
          };

          return updatedNode;
        });
        showSuccess(`${node.displayName} updated`);
      } catch (error) {
        showError(error);
      }
    },
    [dirtyFields, node, reset, setNode, updateRenderingMutation]
  );

  const submit = handleSubmit(updateRendering);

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
