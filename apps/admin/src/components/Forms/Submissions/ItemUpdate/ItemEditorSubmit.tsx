import { useNodeContext } from '@/contexts/nodeContext';
import { UpdateItemDocument, UpdateNodeInput } from '@/graphql/mutations/itemMutations.generated';
import useSaveShortcut from '@/hooks/useSaveShortcut';
import { UpdateItemInput } from '@/types/__generated__/graphql';
import { buildItemDefaultValues } from '@/utils/buildDefaultValues';
import { showError, showSuccess } from '@/utils/snackbar';
import { useMutation } from '@apollo/client/react';
import { Button } from '@mui/material';
import { useCallback } from 'react';
import { FieldValues, useFormContext, useFormState } from 'react-hook-form';

const ITEM_FIELD_MAP: Record<string, keyof UpdateNodeInput> = {
  item_name: 'name',
  item_display_name: 'displayName',
  item_description: 'description',
  item_sort_order: 'sortOrder',
};

const buildUpdateInput = (
  values: FieldValues,
  dirtyFields: ReturnType<typeof useFormState>['dirtyFields']
): UpdateItemInput => {
  const input: UpdateItemInput = {};
  const fields: NonNullable<UpdateItemInput['fields']> = [];

  Object.keys(dirtyFields).forEach((key) => {
    const itemProperty = ITEM_FIELD_MAP[key];

    if (itemProperty) {
      if (!input.node) input.node = {};
      input.node[itemProperty] = values[key];
    } else {
      fields.push({
        templateFieldId: key,
        value: values[key],
      });
    }
  });

  if (fields.length > 0) {
    input.fields = fields;
  }

  return input;
};

export default function ItemEditorSubmit() {
  const { node, setNode } = useNodeContext();

  const { control, handleSubmit, reset } = useFormContext();

  const [updateItemMutation, { loading }] = useMutation(UpdateItemDocument);

  const { isDirty, dirtyFields } = useFormState({
    control,
  });

  const updateItem = useCallback(
    async (values: FieldValues) => {
      if (!node || Object.keys(dirtyFields).length === 0) return;

      const input = buildUpdateInput(values, dirtyFields);

      try {
        const result = await updateItemMutation({
          variables: {
            itemNodeId: node.id,
            input,
          },
        });

        if (result.error) {
          showError(result.error);
          return;
        }

        const updatedItem = result.data?.updateItem;
        if (!updatedItem) return;

        const newDefaultValues = buildItemDefaultValues(updatedItem);
        reset(newDefaultValues, {
          keepDefaultValues: false,
          keepDirty: false,
          keepDirtyValues: false,
        });
        setNode(updatedItem.node);
        showSuccess(`${node.displayName} updated`);
      } catch (error) {
        showError(error);
      }
    },
    [dirtyFields, node, reset, setNode, updateItemMutation]
  );

  const submit = handleSubmit(updateItem);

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
