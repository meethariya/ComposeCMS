import { useNodeContext } from '@/contexts/nodeContext';
import { UpdateItemDocument } from '@/graphql/mutations/itemMutations.generated';
import useSaveShortcut from '@/hooks/useSaveShortcut';
import { UpdateItemInput } from '@/types/__generated__/graphql';
import { buildItemDefaultValues } from '@/utils/buildDefaultValues';
import { ErrorLike } from '@apollo/client';
import { useMutation } from '@apollo/client/react';
import { Button } from '@mui/material';
import { useCallback } from 'react';
import { FieldValues, useFormContext, useFormState } from 'react-hook-form';

const FIELD_MAP = new Set<string>([
  'name',
  'displayName',
  'description',
  'sortOrder',
  'baseTemplates',
]);

const buildUpdateInput = (
  values: FieldValues,
  dirtyFields: ReturnType<typeof useFormState>['dirtyFields']
): UpdateItemInput => {
  const input: UpdateItemInput = {};
  const fields: NonNullable<UpdateItemInput['fields']> = [];

  // Object.keys(dirtyFields).forEach((key) => {
  //   if (FIELD_MAP.has(key)) {
  //     if (!input.node) input.node = {};
  //     input.node[key] = values[key];
  //   } else {
  //     fields.push({
  //       templateFieldId: key,
  //       value: values[key],
  //     });
  //   }
  // });

  if (fields.length > 0) {
    input.fields = fields;
  }

  return input;
};

export default function TemplateDesignerSubmit() {
  const { node, setNode } = useNodeContext();

  const { control, handleSubmit, reset } = useFormContext();

  const [updateItemMutation, { loading }] = useMutation(UpdateItemDocument);

  const { isDirty, dirtyFields } = useFormState({
    control,
  });

  const updateTemplate = useCallback(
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
          console.warn(result.error);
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
      } catch (error) {
        console.warn(error as ErrorLike);
      }
    },
    [dirtyFields, node, reset, setNode, updateItemMutation]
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
