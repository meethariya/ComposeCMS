import { allTypeCaster } from '@/atoms/FieldResolver/FieldResolver';
import { GetItemByIdQuery } from '@/graphql/queries/items.generated';
import { GetFolderQuery } from '@/graphql/queries/nodes.generated';
import { GetTemplateByNodeIdQuery } from '@/graphql/queries/templates.generated';
import { KnownTypes } from '@/types/FieldType';

export function buildItemDefaultValues(
  item: GetItemByIdQuery['item'] | undefined
): Record<string, unknown> {
  if (!item) {
    return {};
  }

  const op: Record<string, unknown> = {
    item_name: allTypeCaster(KnownTypes.SINGLE_LINE_TEXT, 'STRING', item.node.name),

    item_display_name: allTypeCaster(KnownTypes.SINGLE_LINE_TEXT, 'STRING', item.node.displayName),

    item_description: allTypeCaster(KnownTypes.MULTI_LINE_TEXT, 'STRING', item.node.description),

    item_sort_order: allTypeCaster(KnownTypes.INTEGER, 'INTEGER', item.node.sortOrder),
  };

  item.groups.forEach((group) => {
    group.fields.forEach((field) => {
      op[field.templateField.id] = allTypeCaster(
        field.templateField.fieldType.name,
        field.templateField.fieldType.storageType,
        field.value
      );
    });
  });

  return op;
}

export function buildNodeDefaultValues(
  node: GetFolderQuery['node'] | undefined
): Record<string, unknown> {
  if (!node) {
    return {};
  }

  const op: Record<string, unknown> = {
    item_name: allTypeCaster(KnownTypes.SINGLE_LINE_TEXT, 'STRING', node.name),

    item_display_name: allTypeCaster(KnownTypes.SINGLE_LINE_TEXT, 'STRING', node.displayName),

    item_description: allTypeCaster(KnownTypes.MULTI_LINE_TEXT, 'STRING', node.description),

    item_sort_order: allTypeCaster(KnownTypes.INTEGER, 'INTEGER', node.sortOrder),
  };

  return op;
}

export function buildTemplateSettingsDefaultValues(
  template?: Pick<
    NonNullable<GetTemplateByNodeIdQuery['template']>,
    'id' | 'node' | 'baseTemplates'
  > | null
): Record<string, unknown> {
  if (!template) return {};

  const op: Record<string, unknown> = {
    templateId: allTypeCaster(KnownTypes.SINGLE_LINE_TEXT, 'STRING', template.id),

    name: allTypeCaster(KnownTypes.SINGLE_LINE_TEXT, 'STRING', template.node.name),

    displayName: allTypeCaster(KnownTypes.SINGLE_LINE_TEXT, 'STRING', template.node.displayName),

    description: allTypeCaster(KnownTypes.MULTI_LINE_TEXT, 'STRING', template.node.description),

    sortOrder: allTypeCaster(KnownTypes.INTEGER, 'INTEGER', template.node.sortOrder),

    baseTemplates: allTypeCaster(
      KnownTypes.TREELIST,
      'JSON',
      template.baseTemplates.map((bt) => {
        return {
          id: bt.node.id,
          displayName: bt.node.displayName,
        };
      })
    ),
  };

  return op;
}

export function buildTemplateDesignerDefaultValues(
  template?: Pick<NonNullable<GetTemplateByNodeIdQuery['template']>, 'id' | 'groups'> | null
): Record<string, unknown> {
  if (!template) return {};

  const op: Record<string, unknown> = {
    templateId: template.id,
  };

  template.groups.forEach((group) => {
    op[`group##${group.node.id}##id`] = allTypeCaster(
      KnownTypes.SINGLE_LINE_TEXT,
      'STRING',
      group.node.id
    );
    op[`group##${group.node.id}##name`] = allTypeCaster(
      KnownTypes.SINGLE_LINE_TEXT,
      'STRING',
      group.node.name
    );

    group.fields.forEach((field) => {
      op[`group##${group.node.id}##field$$${field.id}$$id`] = allTypeCaster(
        KnownTypes.SINGLE_LINE_TEXT,
        'STRING',
        field.id
      );
      op[`group##${group.node.id}##field$$${field.id}$$name`] = allTypeCaster(
        KnownTypes.SINGLE_LINE_TEXT,
        'STRING',
        field.node.name
      );
      op[`group##${group.node.id}##field$$${field.id}$$type`] = allTypeCaster(
        KnownTypes.SINGLE_LINE_TEXT,
        'STRING',
        field.fieldType.id
      );
      op[`group##${group.node.id}##field$$${field.id}$$source`] = allTypeCaster(
        KnownTypes.SINGLE_LINE_TEXT,
        'STRING',
        field.source
      );
      op[`group##${group.node.id}##field$$${field.id}$$isShared`] = allTypeCaster(
        KnownTypes.CHECKBOX,
        'BOOLEAN',
        field.isShared
      );
      op[`group##${group.node.id}##field$$${field.id}$$isUnversioned`] = allTypeCaster(
        KnownTypes.CHECKBOX,
        'BOOLEAN',
        field.isUnversioned
      );
    });
  });

  return op;
}
