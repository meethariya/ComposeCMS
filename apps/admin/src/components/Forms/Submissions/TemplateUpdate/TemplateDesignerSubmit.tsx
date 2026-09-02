import {
  TemplateDesignerDocument,
  UpdateTemplateDesignerInput,
} from '@/graphql/mutations/templateMutations.generated';
import useSaveShortcut from '@/hooks/useSaveShortcut';
import { buildTemplateDesignerDefaultValues } from '@/utils/buildDefaultValues';
import { ErrorLike } from '@apollo/client';
import { useMutation } from '@apollo/client/react';
import { Button } from '@mui/material';
import { useCallback } from 'react';
import { FieldValues, useFormContext, useFormState } from 'react-hook-form';

const buildDesignerInput = (
  values: FieldValues,
  dirtyFields: ReturnType<typeof useFormState>['dirtyFields']
): UpdateTemplateDesignerInput => {
  const uuidPattern = '[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}';
  const dirtyKeys = new Set(Object.keys(dirtyFields));
  const groupIds = new Set<string>();
  const fieldIds = new Map<string, Set<string>>();

  Object.keys(values).forEach((key) => {
    const groupMatch = key.match(new RegExp(`^group##(${uuidPattern})##`, 'i'));
    if (!groupMatch) return;

    const [, groupId] = groupMatch;
    groupIds.add(groupId);

    const fieldMatch = key.match(
      new RegExp(`^group##(${uuidPattern})##field\\$\\$(${uuidPattern})\\$\\$`, 'i')
    );
    if (!fieldMatch) return;

    const [, fieldGroupId, fieldId] = fieldMatch;
    if (!fieldIds.has(fieldGroupId)) fieldIds.set(fieldGroupId, new Set());
    fieldIds.get(fieldGroupId)?.add(fieldId);
  });

  const input: UpdateTemplateDesignerInput = {
    groups: [],
    templateId: values.templateId,
  };

  groupIds.forEach((groupId) => {
    const groupKey = `group##${groupId}##`;
    const group = {
      id: values[`${groupKey}id`],
      node: {},
      fields: [],
    } as UpdateTemplateDesignerInput['groups'][number];

    if (dirtyKeys.has(`${groupKey}name`)) {
      group.node.name = values[`${groupKey}name`];
    }

    fieldIds.get(groupId)?.forEach((fieldId) => {
      const fieldKey = `${groupKey}field$$${fieldId}$$`;
      const field = {
        id: values[`${fieldKey}id`],
      } as NonNullable<UpdateTemplateDesignerInput['groups'][number]['fields']>[number];

      if (dirtyKeys.has(`${fieldKey}name`)) {
        field.node = { name: values[`${fieldKey}name`] };
      }
      if (dirtyKeys.has(`${fieldKey}type`)) {
        field.fieldTypeId = values[`${fieldKey}type`];
      }
      if (dirtyKeys.has(`${fieldKey}source`)) {
        field.source = values[`${fieldKey}source`];
      }
      if (dirtyKeys.has(`${fieldKey}isShared`)) {
        field.isShared = values[`${fieldKey}isShared`];
      }
      if (dirtyKeys.has(`${fieldKey}isUnversioned`)) {
        field.isUnversioned = values[`${fieldKey}isUnversioned`];
      }

      group.fields?.push(field);
    });

    input.groups.push(group);
  });

  return input;
};

export default function TemplateDesignerSubmit() {
  const { control, handleSubmit, reset } = useFormContext();

  const [templateDesignerDocument, { loading }] = useMutation(TemplateDesignerDocument);

  const { isDirty, dirtyFields } = useFormState({
    control,
  });

  const updateTemplate = useCallback(
    async (values: FieldValues) => {
      if (Object.keys(dirtyFields).length === 0) return;

      const input = buildDesignerInput(values, dirtyFields);

      try {
        const result = await templateDesignerDocument({
          variables: {
            input,
          },
        });

        if (result.error) {
          console.warn(result.error);
          return;
        }

        const updatedTemplate = result.data?.templateDesigner;
        if (!updatedTemplate) return;

        const newDefaultValues = buildTemplateDesignerDefaultValues(updatedTemplate);
        reset(newDefaultValues, {
          keepDefaultValues: false,
          keepDirty: false,
          keepDirtyValues: false,
        });
      } catch (error) {
        console.warn(error as ErrorLike);
      }
    },
    [dirtyFields, reset, templateDesignerDocument]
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
