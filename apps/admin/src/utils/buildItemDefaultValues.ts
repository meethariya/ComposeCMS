import { allTypeCaster } from '@/atoms/FieldResolver/FieldResolver';
import { GetItemByIdQuery } from '@/graphql/queries/items.generated';
import { KnownTypes, StorageType } from '@/types/FieldType';

export default function buildItemDefaultValues(
  item: GetItemByIdQuery['item'] | undefined
): Record<string, unknown> {
  if (!item) {
    return {};
  }

  return {
    item_name: allTypeCaster(KnownTypes.SINGLE_LINE_TEXT, StorageType.STRING, item.name),

    item_display_name: allTypeCaster(
      KnownTypes.SINGLE_LINE_TEXT,
      StorageType.STRING,
      item.displayName
    ),

    item_description: allTypeCaster(
      KnownTypes.MULTI_LINE_TEXT,
      StorageType.STRING,
      item.description
    ),

    item_sort_order: allTypeCaster(KnownTypes.INTEGER, StorageType.INTEGER, item.sortOrder),

    ...Object.fromEntries(
      item.fields.map((field) => [
        field.id,
        allTypeCaster(
          field.templateField.fieldType.name,
          field.templateField.fieldType.storageType,
          field.value
        ),
      ])
    ),
  };
}
