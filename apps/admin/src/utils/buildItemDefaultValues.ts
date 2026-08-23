import { allTypeCaster } from '@/atoms/FieldResolver/FieldResolver';
import { GetItemByIdQuery } from '@/graphql/queries/items.generated';
import { KnownTypes } from '@/types/FieldType';

export default function buildItemDefaultValues(
  item: GetItemByIdQuery['item'] | undefined
): Record<string, unknown> {
  if (!item) {
    return {};
  }

  return {
    item_name: allTypeCaster(KnownTypes.SINGLE_LINE_TEXT, 'STRING', item.node.name),

    item_display_name: allTypeCaster(KnownTypes.SINGLE_LINE_TEXT, 'STRING', item.node.displayName),

    item_description: allTypeCaster(KnownTypes.MULTI_LINE_TEXT, 'STRING', item.node.description),

    item_sort_order: allTypeCaster(KnownTypes.INTEGER, 'INTEGER', item.node.sortOrder),

    ...Object.fromEntries(
      item.fields
        .flatMap((fieldGroup) => fieldGroup.fields)
        .map((field) => [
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
