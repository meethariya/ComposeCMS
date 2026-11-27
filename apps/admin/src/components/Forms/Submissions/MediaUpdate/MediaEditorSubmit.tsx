import { NodeDataType, useNodeContext } from '@/contexts/nodeContext';
import {
  UpdateMediaDocument,
  UpdateMediaInput,
} from '@/graphql/mutations/mediaMutations.generated';
import useSaveShortcut from '@/hooks/useSaveShortcut';
import { buildMediaDefaultValues } from '@/utils/buildDefaultValues';
import { showError, showSuccess } from '@/utils/snackbar';
import { useMutation } from '@apollo/client/react';
import { Button } from '@mui/material';
import { useCallback } from 'react';
import { FieldValues, useFormContext, useFormState } from 'react-hook-form';

const MEDIA_NODE_FIELDS = ['name', 'displayName', 'description', 'sortOrder'] as const;

const buildUpdateInput = (
  mediaId: string,
  values: FieldValues,
  dirtyFields: ReturnType<typeof useFormState>['dirtyFields']
): UpdateMediaInput => {
  const input: UpdateMediaInput = { id: mediaId };

  Object.keys(dirtyFields).forEach((key) => {
    if (MEDIA_NODE_FIELDS.includes(key as (typeof MEDIA_NODE_FIELDS)[number])) {
      input.node ??= {};
      input.node[key as (typeof MEDIA_NODE_FIELDS)[number]] = values[key];
      return;
    }

    if (
      key === 'assetId' ||
      key === 'publicId' ||
      key === 'secureUrl' ||
      key === 'version' ||
      key === 'height' ||
      key === 'width'
    ) {
      input[key] = values[key];
    }
  });

  return input;
};

type MediaEditorSubmitProps = {
  mediaId: string;
};

export default function MediaEditorSubmit({ mediaId }: MediaEditorSubmitProps) {
  const { node, setNode } = useNodeContext();
  const { control, handleSubmit, reset } = useFormContext();
  const [updateMediaMutation, { loading }] = useMutation(UpdateMediaDocument);
  const { isDirty, dirtyFields } = useFormState({ control });

  const updateMedia = useCallback(
    async (values: FieldValues) => {
      if (!node || Object.keys(dirtyFields).length === 0) return;

      const input = buildUpdateInput(mediaId, values, dirtyFields);

      try {
        const result = await updateMediaMutation({ variables: { input } });

        if (result.error) {
          showError(result.error);
          return;
        }

        const updatedMedia = result.data?.updateMedia;
        if (!updatedMedia) return;

        reset(buildMediaDefaultValues(updatedMedia), {
          keepDefaultValues: false,
          keepDirty: false,
          keepDirtyValues: false,
        });

        setNode((oldNode) => {
          if (!oldNode) return undefined;

          const updatedNode: NodeDataType = {
            id: updatedMedia.node.id,
            displayName: updatedMedia.node.displayName,
            nodeType: updatedMedia.node.nodeType,
            hasChildren: updatedMedia.node.hasChildren,
            path: updatedMedia.node.path,
            parentId: updatedMedia.node.parentId,
          };

          return updatedNode;
        });
        showSuccess(`${node.displayName} updated`);
      } catch (error) {
        showError(error);
      }
    },
    [dirtyFields, mediaId, node, reset, setNode, updateMediaMutation]
  );

  const submit = handleSubmit(updateMedia);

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
