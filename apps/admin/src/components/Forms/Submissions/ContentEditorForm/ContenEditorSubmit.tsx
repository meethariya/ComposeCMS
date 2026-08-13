import { useItemContext } from '@/contexts/itemContext';
import { UpdateItemWithFieldsDocument } from '@/graphql/mutations/itemMutations.generated';
import { UpdateItemInput } from '@/types/__generated__/graphql';
import buildItemDefaultValues from '@/utils/buildItemDefaultValues';
import { ErrorLike } from '@apollo/client';
import { useMutation } from '@apollo/client/react';
import { Button } from '@mui/material';
import { FieldValues, useFormContext, useFormState } from 'react-hook-form';

const ITEM_FIELD_MAP: Record<string, keyof UpdateItemInput> = {
  item_name: 'name',
  item_display_name: 'displayName',
  item_description: 'description',
  item_sort_order: 'sortOrder',
};

export default function ContentEditorSubmit() {
  const { item, setItem } = useItemContext();

  const { control, handleSubmit, reset } = useFormContext();

  const [updateItemWithFields, { loading }] = useMutation(UpdateItemWithFieldsDocument);

  const { isDirty, dirtyFields } = useFormState({
    control,
  });

  function buildUpdateInput(values: FieldValues): UpdateItemInput {
    const input: UpdateItemInput = {};
    const fields: NonNullable<UpdateItemInput['fields']> = [];

    Object.keys(dirtyFields).forEach((key) => {
      const itemProperty = ITEM_FIELD_MAP[key];

      if (itemProperty) {
        input[itemProperty] = values[key];
      } else {
        fields.push({
          id: key,
          value: values[key],
        });
      }
    });

    if (fields.length > 0) {
      input.fields = fields;
    }

    return input;
  }

  async function updateItem(values: FieldValues) {
    if (!item || Object.keys(dirtyFields).length === 0) return;

    const input = buildUpdateInput(values);

    try {
      const result = await updateItemWithFields({
        variables: {
          id: item.id,
          input,
        },
      });

      if (result.error) {
        console.warn(result.error);
        return;
      }

      const updatedItem = result.data?.updateItemWithFields;
      if (!updatedItem) return;

      const newDefaultValues = buildItemDefaultValues(updatedItem);
      reset(newDefaultValues, {
        keepDefaultValues: false,
        keepDirty: false,
        keepDirtyValues: false,
      });
      setItem(updatedItem);
    } catch (error) {
      console.warn(error as ErrorLike);
    }
  }

  const submit = handleSubmit(updateItem);

  return (
    <Button
      variant="contained"
      type="button"
      onClick={submit}
      disabled={!isDirty || loading}
      className={loading ? 'is-saving' : ''}
      sx={{
        '&.is-saving ~ .reset-button': {
          pointerEvents: 'none',
          opacity: 0.65,
        },
      }}
    >
      {loading ? 'Saving...' : 'Save'}
    </Button>
  );
}
