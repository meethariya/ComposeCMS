import { allTypeCaster } from '@/atoms/FieldResolver/FieldResolver';
import { GetItemByIdQuery } from '@/graphql/queries/items.generated';
import { GetLayoutByNodeIdQuery } from '@/graphql/queries/layout.generated';
import { GetMediaByNodeIdQuery } from '@/graphql/queries/media.generated';
import { GetFolderQuery } from '@/graphql/queries/nodes.generated';
import { GetPlaceholderByNodeIdQuery } from '@/graphql/queries/placeholder.generated';
import { GetRenderingByNodeIdQuery } from '@/graphql/queries/renderings.generated';
import { GetSiteByNodeIdQuery } from '@/graphql/queries/site.generated';
import {
  GetTemplateByNodeIdQuery,
  GetTemplateFieldByNodeIdQuery,
} from '@/graphql/queries/templates.generated';
import { KnownTypes } from '@/types/FieldType';

export type TemplateDesignerForm = {
  templateId: string;
  groups: {
    id?: string;
    name: string;
    fields: {
      id?: string;
      name: string;
      type: string;
      source?: string;
      isShared: boolean;
      isUnversioned: boolean;
    }[];
  }[];
};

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
    'id' | 'node' | 'baseTemplates' | 'layout'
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

    layoutId: allTypeCaster(KnownTypes.DROPLINK, 'UUID', {
      id: template.layout?.node.id,
      displayName: template.layout?.node.displayName,
    }),
  };

  return op;
}

export function buildTemplateDesignerDefaultValues(
  defaultTypeId: string,
  template?: Pick<NonNullable<GetTemplateByNodeIdQuery['template']>, 'id' | 'groups'> | null
): TemplateDesignerForm | undefined {
  if (!template) return undefined;

  const op: TemplateDesignerForm = {
    templateId: template.id,
    groups: [],
  };

  template.groups.forEach((group) => {
    const groupObj: TemplateDesignerForm['groups'][number] = {
      id: allTypeCaster(KnownTypes.SINGLE_LINE_TEXT, 'STRING', group.node.id) as string,
      name: allTypeCaster(KnownTypes.SINGLE_LINE_TEXT, 'STRING', group.node.name) as string,
      fields: [],
    };

    group.fields.forEach((field) => {
      const fieldObj: TemplateDesignerForm['groups'][number]['fields'][number] = {
        id: allTypeCaster(KnownTypes.SINGLE_LINE_TEXT, 'STRING', field.id) as string,
        name: allTypeCaster(KnownTypes.SINGLE_LINE_TEXT, 'STRING', field.node.name) as string,
        type: allTypeCaster(KnownTypes.SINGLE_LINE_TEXT, 'STRING', field.fieldType.id) as string,
        source: allTypeCaster(KnownTypes.SINGLE_LINE_TEXT, 'STRING', field.source) as string,
        isShared: allTypeCaster(KnownTypes.CHECKBOX, 'BOOLEAN', field.isShared) as boolean,
        isUnversioned: allTypeCaster(
          KnownTypes.CHECKBOX,
          'BOOLEAN',
          field.isUnversioned
        ) as boolean,
      };
      groupObj.fields.push(fieldObj);
    });

    if (defaultTypeId) {
      groupObj.fields.push({
        name: '',
        type: defaultTypeId,
        source: '',
        isShared: false,
        isUnversioned: false,
      });
    }

    op.groups.push(groupObj);
  });

  if (defaultTypeId) {
    op.groups.push({
      name: '',
      fields: [],
    });
  }

  return op;
}

export function buildTemplateFieldDefaultValues(
  templateField?: Omit<NonNullable<GetTemplateFieldByNodeIdQuery['templateField']>, '__typename'>
) {
  if (!templateField) return undefined;

  const op: Record<string, unknown> = {
    id: templateField.id,

    name: allTypeCaster(KnownTypes.SINGLE_LINE_TEXT, 'STRING', templateField.node.name),

    displayName: allTypeCaster(
      KnownTypes.SINGLE_LINE_TEXT,
      'STRING',
      templateField.node.displayName
    ),

    description: allTypeCaster(
      KnownTypes.MULTI_LINE_TEXT,
      'STRING',
      templateField.node.description
    ),

    sortOrder: allTypeCaster(KnownTypes.INTEGER, 'INTEGER', templateField.node.sortOrder),

    fieldTypeId: templateField.fieldType.id,

    source: allTypeCaster(KnownTypes.SINGLE_LINE_TEXT, 'STRING', templateField.source),

    defaultValue: allTypeCaster(
      templateField.fieldType.name,
      templateField.fieldType.storageType,
      templateField.defaultValue
    ),

    isShared: allTypeCaster(KnownTypes.CHECKBOX, 'BOOLEAN', templateField.isShared),

    isUnversioned: allTypeCaster(KnownTypes.CHECKBOX, 'BOOLEAN', templateField.isUnversioned),

    isRequired: allTypeCaster(KnownTypes.CHECKBOX, 'BOOLEAN', templateField.isRequired),

    regex: allTypeCaster(KnownTypes.SINGLE_LINE_TEXT, 'STRING', templateField.regex),

    minLength: allTypeCaster(KnownTypes.INTEGER, 'INTEGER', templateField.minLength),

    maxLength: allTypeCaster(KnownTypes.INTEGER, 'INTEGER', templateField.maxLength),

    minValue: allTypeCaster(KnownTypes.INTEGER, 'INTEGER', templateField.minValue),

    maxValue: allTypeCaster(KnownTypes.INTEGER, 'INTEGER', templateField.maxValue),
  };

  return op;
}

export function buildMediaDefaultValues(
  media?: Omit<NonNullable<GetMediaByNodeIdQuery['media']>, '__typename'>
): Record<string, unknown> {
  if (!media) return {};

  const op: Record<string, unknown> = {
    name: allTypeCaster(KnownTypes.SINGLE_LINE_TEXT, 'STRING', media.node.name),
    displayName: allTypeCaster(KnownTypes.SINGLE_LINE_TEXT, 'STRING', media.node.displayName),
    description: allTypeCaster(KnownTypes.MULTI_LINE_TEXT, 'STRING', media.node.description),
    sortOrder: allTypeCaster(KnownTypes.INTEGER, 'INTEGER', media.node.sortOrder),
    assetId: allTypeCaster(KnownTypes.SINGLE_LINE_TEXT, 'STRING', media.assetId),
    publicId: allTypeCaster(KnownTypes.SINGLE_LINE_TEXT, 'STRING', media.publicId),
    secureUrl: allTypeCaster(KnownTypes.SINGLE_LINE_TEXT, 'STRING', media.secureUrl),
    version: allTypeCaster(KnownTypes.NUMBER, 'INTEGER', media.version),
  };

  return op;
}

export function buildRenderingDefaultValues(
  rendering?: Omit<NonNullable<GetRenderingByNodeIdQuery['rendering']>, '__typename'>
): Record<string, unknown> {
  if (!rendering) return {};

  const op: Record<string, unknown> = {
    name: allTypeCaster(KnownTypes.SINGLE_LINE_TEXT, 'STRING', rendering.node.name),
    displayName: allTypeCaster(KnownTypes.SINGLE_LINE_TEXT, 'STRING', rendering.node.displayName),
    description: allTypeCaster(KnownTypes.MULTI_LINE_TEXT, 'STRING', rendering.node.description),
    sortOrder: allTypeCaster(KnownTypes.INTEGER, 'INTEGER', rendering.node.sortOrder),

    componentName: allTypeCaster(KnownTypes.SINGLE_LINE_TEXT, 'STRING', rendering.componentName),
    datasourceTemplateId: allTypeCaster(KnownTypes.DROPLINK, 'UUID', {
      id: rendering.datasourceTemplate?.node.id,
      displayName: rendering.datasourceTemplate?.node.displayName,
    }),

    parametersTemplateId: allTypeCaster(KnownTypes.DROPLINK, 'UUID', {
      id: rendering.parametersTemplate?.node.id,
      displayName: rendering.parametersTemplate?.node.displayName,
    }),
    placeholderIds: allTypeCaster(
      KnownTypes.TREELIST,
      'JSON',
      rendering.placeholders.map((placeholder) => {
        return {
          id: placeholder.node.id,
          displayName: placeholder.node.displayName,
        };
      })
    ),
  };

  return op;
}

export function buildLayoutDefaultValues(
  layout?: Omit<NonNullable<GetLayoutByNodeIdQuery['layout']>, '__typename'>
): Record<string, unknown> {
  if (!layout) return {};

  return {
    name: allTypeCaster(KnownTypes.SINGLE_LINE_TEXT, 'STRING', layout.node.name),
    displayName: allTypeCaster(KnownTypes.SINGLE_LINE_TEXT, 'STRING', layout.node.displayName),
    description: allTypeCaster(KnownTypes.MULTI_LINE_TEXT, 'STRING', layout.node.description),
    sortOrder: allTypeCaster(KnownTypes.INTEGER, 'INTEGER', layout.node.sortOrder),
    placeholderIds: allTypeCaster(
      KnownTypes.TREELIST,
      'JSON',
      layout.placeholders.map((placeholder) => ({
        id: placeholder.node.id,
        displayName: placeholder.node.displayName,
      }))
    ),
  };
}

export function buildPlaceholderDefaultValues(
  placeholder?: Omit<NonNullable<GetPlaceholderByNodeIdQuery['placeholder']>, '__typename'>
): Record<string, unknown> {
  if (!placeholder) return {};

  return {
    name: allTypeCaster(KnownTypes.SINGLE_LINE_TEXT, 'STRING', placeholder.node.name),
    displayName: allTypeCaster(KnownTypes.SINGLE_LINE_TEXT, 'STRING', placeholder.node.displayName),
    description: allTypeCaster(KnownTypes.MULTI_LINE_TEXT, 'STRING', placeholder.node.description),
    sortOrder: allTypeCaster(KnownTypes.INTEGER, 'INTEGER', placeholder.node.sortOrder),
    key: allTypeCaster(KnownTypes.SINGLE_LINE_TEXT, 'STRING', placeholder.key),
    allowedRenderingIds: allTypeCaster(
      KnownTypes.TREELIST,
      'JSON',
      placeholder.allowedRenderings.map((rendering) => {
        return {
          id: rendering.node.id,
          displayName: rendering.node.displayName,
        };
      })
    ),
  };
}

export function buildSiteDefaultValues(
  site?: Omit<NonNullable<GetSiteByNodeIdQuery['site']>, '__typename'>
): Record<string, unknown> {
  if (!site) return {};

  return {
    name: allTypeCaster(KnownTypes.SINGLE_LINE_TEXT, 'STRING', site.node.name),
    displayName: allTypeCaster(KnownTypes.SINGLE_LINE_TEXT, 'STRING', site.node.displayName),
    description: allTypeCaster(KnownTypes.MULTI_LINE_TEXT, 'STRING', site.node.description),
    domain: allTypeCaster(KnownTypes.SINGLE_LINE_TEXT, 'STRING', site.domain),
    sortOrder: allTypeCaster(KnownTypes.INTEGER, 'INTEGER', site.node.sortOrder),
    defaultLocale: allTypeCaster(KnownTypes.DROPLINK, 'UUID', site.defaultLocale.id),
    allowed_locales: site.locales.map((locale) => locale.id),
    rootNodeId: allTypeCaster(KnownTypes.DROPLINK, 'UUID', {
      id: site.rootNode?.id,
      displayName: site.rootNode?.displayName,
    }),
  };
}
