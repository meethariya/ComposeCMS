import FieldWrapper from '@/atoms/FieldWrapper/FieldWrapper';
import NodePicker from '@/components/Forms/Fields/NodePicker/NodePicker';
import NumberInput from '@/components/Forms/Fields/Number/Number';
import SelectField from '@/components/Forms/Fields/Select/SelectField';
import TextField from '@/components/Forms/Fields/Text/Text';
import TextArea from '@/components/Forms/Fields/TextArea/TextArea';
import FormContainer from '@/components/Forms/FormContainer/FormContainer';
import SiteSubmit from '@/components/Forms/Submissions/SiteUpdate/SiteSubmit';
import { useNodeContext } from '@/contexts/nodeContext';
import {
  GetAllLocalesDocument,
  GetSiteByNodeIdDocument,
  NodeType,
} from '@/graphql/queries/site.generated';
import { buildSiteDefaultValues } from '@/utils/buildDefaultValues';
import { useQuery } from '@apollo/client/react';
import {
  Box,
  Chip,
  Divider,
  FormControl,
  FormHelperText,
  MenuItem,
  Select,
  Skeleton,
  Stack,
  Typography,
} from '@mui/material';
import { useEffect } from 'react';
import { useController, useFormContext, useWatch } from 'react-hook-form';

const ALLOWED_ROOT_NODE_TYPE = new Set<NodeType>(['FOLDER']);

export default function SiteEditor() {
  const { node } = useNodeContext();
  const {
    data,
    loading: siteLoading,
    error: siteError,
    refetch,
  } = useQuery(GetSiteByNodeIdDocument, {
    variables: { nodeId: node?.id ?? 'DEFAULT-UUID' },
    skip: !node || node.nodeType !== 'SITE',
  });
  const {
    data: localeData,
    loading: localesLoading,
    error: localesError,
  } = useQuery(GetAllLocalesDocument, {
    skip: !node || node.nodeType !== 'SITE',
  });
  const site = data?.site;
  const locales = localeData?.locales ?? [];

  if (siteLoading || localesLoading) return <FormSkeleton />;
  if (siteError)
    return (
      <Typography>
        Error loading {node?.nodeType}: {JSON.stringify(siteError.message)}
      </Typography>
    );
  if (localesError)
    return <Typography>Error loading locales: {JSON.stringify(localesError.message)}</Typography>;
  if (!site) return <></>;

  return (
    <FormContainer key={`form-${site.id}`} defaultValues={buildSiteDefaultValues(site)}>
      <Box
        sx={{
          display: 'flex',
          justifyContent: 'space-between',
          alignItems: 'center',
          width: '100%',
          marginBottom: '2rem',
        }}
      >
        <Typography variant="h3">{site.node.displayName}</Typography>
        <Box
          sx={{ display: 'flex', justifyContent: 'flex-end', alignItems: 'center', gap: '1rem' }}
        >
          <SiteSubmit site={site} refetchSite={refetch} />
        </Box>
      </Box>

      <FieldWrapper
        displayName="Name"
        description="Name of the site"
        isShared
        isUnversioned
        id={`${site.id}-name`}
        name="name"
        isRequired
      >
        <TextField name="name" id={`${site.id}-name`} rules={{ required: 'Name is required' }} />
      </FieldWrapper>
      <FieldWrapper
        displayName="Display name"
        description="Display name of the site"
        isShared
        isUnversioned
        id={`${site.id}-display-name`}
        name="displayName"
        isRequired
      >
        <TextField name="displayName" id={`${site.id}-display-name`} />
      </FieldWrapper>
      <FieldWrapper
        displayName="Description"
        name="description"
        description="Description of the site"
        isRequired={false}
        isShared
        isUnversioned
        id={`${site.id}-description`}
      >
        <TextArea name="description" id={`${site.id}-description`} />
      </FieldWrapper>
      <FieldWrapper
        displayName="Domain"
        name="domain"
        description="The URL used to address this site"
        isRequired
        isShared
        isUnversioned
        id={`${site.id}-domain`}
      >
        <TextField
          name="domain"
          id={`${site.id}-domain`}
          rules={{ required: 'Domain is required' }}
        />
      </FieldWrapper>
      <FieldWrapper
        displayName="Sort Order"
        name="sortOrder"
        description="Ascending order"
        isRequired
        isShared
        isUnversioned
        id={`${site.id}-sort_order`}
      >
        <NumberInput name="sortOrder" id={`${site.id}-sort_order`} />
      </FieldWrapper>

      <Divider sx={{ borderWidth: 1, margin: '2rem 0' }} />
      <FieldWrapper
        displayName="Default locale"
        name="defaultLocale"
        description="Locale used as the default for this site"
        isRequired
        isShared
        isUnversioned
        id={`${site.id}-default-locale`}
      >
        <SelectField
          name="defaultLocale"
          id={`${site.id}-default-locale`}
          options={locales.map((locale) => ({
            label: `${locale.name} (${locale.code})`,
            value: locale.id,
          }))}
          rules={{ required: 'Default locale is required' }}
        />
      </FieldWrapper>
      <FieldWrapper
        displayName="Root Node"
        name="rootNodeId"
        description="The root node for this site"
        isRequired={false}
        isShared
        isUnversioned
        id={`${site.id}-root-node`}
      >
        <NodePicker
          allowedNodeTypes={ALLOWED_ROOT_NODE_TYPE}
          hasHierarchy
          multiple={false}
          source={site.node.path}
          name="rootNodeId"
          id={`${site.id}-root-node`}
        />
      </FieldWrapper>
      <FieldWrapper
        displayName="Locales"
        name="allowed_locales"
        description="Locales available for this site, excluding its default locale"
        isRequired={false}
        isShared
        isUnversioned
        id={`${site.id}-locales`}
      >
        <SiteLocalesField name="allowed_locales" id={`${site.id}-locales`} locales={locales} />
      </FieldWrapper>
    </FormContainer>
  );
}

function SiteLocalesField({
  name,
  id,
  locales,
}: {
  name: string;
  id: string;
  locales: { id: string; name: string; code: string }[];
}) {
  const { control, getValues, setValue } = useFormContext();
  const { field, fieldState } = useController({ name, control });
  const selectedDefaultLocale = useWatch({ name: 'defaultLocale', control }) as string;

  useEffect(() => {
    const selectedLocales = getValues(name) as string[] | undefined;
    if (selectedLocales?.includes(selectedDefaultLocale)) {
      setValue(
        name,
        selectedLocales.filter((localeId) => localeId !== selectedDefaultLocale),
        { shouldDirty: true, shouldValidate: true }
      );
    }
  }, [getValues, name, selectedDefaultLocale, setValue]);

  const selectedLocales = (field.value as string[] | undefined) ?? [];
  const availableLocales = locales.filter((locale) => locale.id !== selectedDefaultLocale);

  return (
    <FormControl fullWidth error={!!fieldState.error}>
      <Select
        id={id}
        multiple
        value={selectedLocales}
        onChange={(event) => {
          const value = event.target.value;
          const selected = typeof value === 'string' ? value.split(',') : value;
          field.onChange(selected.filter((localeId) => localeId !== selectedDefaultLocale));
        }}
        onBlur={field.onBlur}
        renderValue={(selected) => (
          <Box sx={{ display: 'flex', gap: 0.5, flexWrap: 'wrap' }}>
            {selected.map((localeId) => {
              const locale = locales.find((option) => option.id === localeId);
              return locale ? (
                <Chip key={locale.id} label={`${locale.name} (${locale.code})`} size="small" />
              ) : null;
            })}
          </Box>
        )}
        size="small"
        sx={{ marginBottom: '1rem' }}
      >
        {availableLocales.map((locale) => (
          <MenuItem key={locale.id} value={locale.id}>
            {locale.name} ({locale.code})
          </MenuItem>
        ))}
      </Select>
      {fieldState.error?.message && <FormHelperText>{fieldState.error.message}</FormHelperText>}
    </FormControl>
  );
}

function FormSkeleton() {
  return (
    <Box sx={{ width: '100%' }}>
      <Box
        sx={{
          display: 'flex',
          justifyContent: 'space-between',
          alignItems: 'center',
          width: '100%',
          marginBottom: '2rem',
        }}
      >
        <Skeleton variant="text" width="25%" height={48} />
        <Box
          sx={{ display: 'flex', justifyContent: 'flex-end', alignItems: 'center', gap: '1rem' }}
        >
          <Skeleton variant="rounded" width={120} height={36} />
          <Skeleton variant="rounded" width={120} height={36} />
        </Box>
      </Box>
      <Stack spacing={3}>
        <FieldWrapperSkeleton labelWidth="60px" descWidth="140px" />
        <FieldWrapperSkeleton labelWidth="100px" descWidth="170px" />
        <FieldWrapperSkeleton labelWidth="90px" descWidth="150px" inputHeight={112} />
        <FieldWrapperSkeleton labelWidth="60px" descWidth="180px" />
        <FieldWrapperSkeleton labelWidth="80px" descWidth="110px" />
        <FieldWrapperSkeleton labelWidth="100px" descWidth="180px" />
        <FieldWrapperSkeleton labelWidth="60px" descWidth="240px" />
      </Stack>
    </Box>
  );
}

function FieldWrapperSkeleton({
  labelWidth,
  descWidth,
  inputHeight = 56,
}: {
  labelWidth: string;
  descWidth: string;
  inputHeight?: number;
}) {
  return (
    <Box>
      <Skeleton variant="text" width={labelWidth} height={20} sx={{ mb: 0.5 }} />
      <Skeleton variant="text" width={descWidth} height={16} sx={{ mb: 1 }} />
      <Skeleton variant="rounded" width="100%" height={inputHeight} />
    </Box>
  );
}
