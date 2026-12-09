'use client';

import { NodeDataType, useNodeContext } from '@/contexts/nodeContext';
import {
  AddSiteLocaleDocument,
  RemoveSiteLocaleDocument,
  UpdateSiteDocument,
  UpdateSiteInput,
} from '@/graphql/mutations/siteMutations.generated';
import { GetSiteByNodeIdQuery } from '@/graphql/queries/site.generated';
import useSaveShortcut from '@/hooks/useSaveShortcut';
import { buildSiteDefaultValues } from '@/utils/buildDefaultValues';
import { showError, showSuccess } from '@/utils/snackbar';
import { useMutation } from '@apollo/client/react';
import { Button } from '@mui/material';
import { useCallback, useState } from 'react';
import { FieldValues, useFormContext, useFormState } from 'react-hook-form';

const SITE_NODE_FIELDS = ['name', 'displayName', 'description', 'sortOrder'] as const;

type Site = NonNullable<GetSiteByNodeIdQuery['site']>;

type SiteSubmitProps = {
  site: Site;
  refetchSite: () => Promise<{ data?: { site?: Site | null } }>;
};

const buildUpdateInput = (
  values: FieldValues,
  dirtyFields: ReturnType<typeof useFormState>['dirtyFields']
): UpdateSiteInput => {
  const input: UpdateSiteInput = {};

  Object.keys(dirtyFields).forEach((key) => {
    if (SITE_NODE_FIELDS.includes(key as (typeof SITE_NODE_FIELDS)[number])) {
      input.node ??= {};
      input.node[key as (typeof SITE_NODE_FIELDS)[number]] = values[key];
      return;
    }

    if (key === 'defaultLocale') input.defaultLocaleId = values.defaultLocale;
    if (key === 'rootNodeId') input.rootNodeId = values.rootNodeId;
    if (key === 'domain') input.domain = values.domain;
  });

  return input;
};

export default function SiteSubmit({ site, refetchSite }: SiteSubmitProps) {
  const { node, setNode } = useNodeContext();
  const { control, handleSubmit, reset } = useFormContext();
  const [updateSiteMutation] = useMutation(UpdateSiteDocument);
  const [addSiteLocaleMutation] = useMutation(AddSiteLocaleDocument);
  const [removeSiteLocaleMutation] = useMutation(RemoveSiteLocaleDocument);
  const { isDirty, dirtyFields } = useFormState({ control });
  const [saving, setSaving] = useState(false);

  const refreshSite = useCallback(async () => {
    const result = await refetchSite();
    const updatedSite = result.data?.site;
    if (!updatedSite) throw new Error('Unable to reload the Site.');

    reset(buildSiteDefaultValues(updatedSite), {
      keepDefaultValues: false,
      keepDirty: false,
      keepDirtyValues: false,
    });

    setNode((oldNode) => {
      if (!oldNode) return undefined;
      const updatedNode: NodeDataType = {
        id: updatedSite.node.id,
        displayName: updatedSite.node.displayName,
        nodeType: updatedSite.node.nodeType,
        hasChildren: updatedSite.node.hasChildren,
        path: updatedSite.node.path,
        parentId: updatedSite.node.parentId,
      };
      return updatedNode;
    });

    return updatedSite;
  }, [refetchSite, reset, setNode]);

  const updateSite = useCallback(
    async (values: FieldValues) => {
      if (!node) return;

      const input = buildUpdateInput(values, dirtyFields);
      const defaultLocaleId = values.defaultLocale as string;
      const desiredLocaleIds = new Set<string>(
        ((values.allowed_locales as string[] | undefined) ?? []).filter(
          (localeId) => localeId !== defaultLocaleId
        )
      );
      const existingLocaleIds = new Set(site.locales.map((locale) => locale.id));
      const localesToAdd = [...desiredLocaleIds].filter(
        (localeId) => !existingLocaleIds.has(localeId)
      );
      const localesToRemove = site.locales
        .filter((locale) => !desiredLocaleIds.has(locale.id))
        .map((locale) => locale.id);
      const shouldUpdateSite = Boolean(
        input.node || input.defaultLocaleId || input.rootNodeId || input.domain !== undefined
      );

      if (!shouldUpdateSite && localesToAdd.length === 0 && localesToRemove.length === 0) return;

      setSaving(true);
      try {
        for (const localeId of localesToAdd) {
          const result = await addSiteLocaleMutation({
            variables: { siteId: site.id, localeId },
          });
          if (result.error) throw result.error;
          if (!result.data?.addLocale) throw new Error('Unable to add the selected Site locale.');
        }

        if (shouldUpdateSite) {
          const result = await updateSiteMutation({
            variables: { siteId: site.id, input },
          });
          if (result.error) throw result.error;
          if (!result.data?.updateSite) throw new Error('Unable to update the Site.');
        }

        for (const localeId of localesToRemove) {
          const result = await removeSiteLocaleMutation({
            variables: { siteId: site.id, localeId },
          });
          if (result.error) throw result.error;
        }

        await refreshSite();
        showSuccess(`${node.displayName} updated`);
      } catch (error) {
        showError(error);
        try {
          await refreshSite();
        } catch (refreshError) {
          showError(refreshError);
        }
      } finally {
        setSaving(false);
      }
    },
    [
      addSiteLocaleMutation,
      dirtyFields,
      node,
      refreshSite,
      removeSiteLocaleMutation,
      site.id,
      site.locales,
      updateSiteMutation,
    ]
  );

  const submit = handleSubmit(updateSite);
  useSaveShortcut(submit, { enabled: isDirty && !saving });

  return (
    <>
      <Button variant="contained" type="button" onClick={submit} disabled={!isDirty || saving}>
        {saving ? 'Saving...' : 'Save'}
      </Button>
      <Button variant="outlined" type="button" onClick={reset} disabled={!isDirty || saving}>
        Reset
      </Button>
    </>
  );
}
