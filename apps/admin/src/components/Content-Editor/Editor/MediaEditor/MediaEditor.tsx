import MediaUploadWidget from '@/atoms/MediaUploadWidget/MediaUploadWidget';
import NumberInput from '@/components/Forms/Fields/Number/Number';
import TextField from '@/components/Forms/Fields/Text/Text';
import TextArea from '@/components/Forms/Fields/TextArea/TextArea';
import FormContainer from '@/components/Forms/FormContainer/FormContainer';
import MediaEditorSubmit from '@/components/Forms/Submissions/MediaUpdate/MediaEditorSubmit';
import { useNodeContext } from '@/contexts/nodeContext';
import { GetMediaByNodeIdDocument } from '@/graphql/queries/media.generated';
import type { CloudinaryUploadResult } from '@/hooks/useMediaUpload';
import { buildMediaDefaultValues } from '@/utils/buildDefaultValues';
import { useQuery } from '@apollo/client/react';
import LaunchIcon from '@mui/icons-material/Launch';
import Box from '@mui/material/Box';
import Skeleton from '@mui/material/Skeleton';
import Stack from '@mui/material/Stack';
import Typography from '@mui/material/Typography';
import { CldImage } from 'next-cloudinary';
import FieldWrapper from '../../../../atoms/FieldWrapper/FieldWrapper';

import { Button } from '@mui/material';
import { JSX, memo } from 'react';
import { useFormContext, useWatch } from 'react-hook-form';

export default function MediaEditor() {
  const { node } = useNodeContext();

  const { data, loading, error } = useQuery(GetMediaByNodeIdDocument, {
    variables: {
      nodeId: node?.id ?? 'DEFAULT-UUID',
    },
    skip: !node || node.nodeType !== 'MEDIA',
  });

  const mediaData = data?.media;

  if (loading) return <FormSkeleton />;

  if (error)
    return (
      <Typography>
        Error loading ${node?.nodeType}: {JSON.stringify(error.message)}
      </Typography>
    );

  if (!mediaData) return <></>;

  const defaultValues = buildMediaDefaultValues(mediaData);

  return (
    <FormContainer key={`form-${mediaData.id}`} defaultValues={defaultValues}>
      <Box
        sx={{
          display: 'flex',
          justifyContent: 'space-between',
          alignItems: 'center',
          width: '100%',
          marginBottom: '2rem',
        }}
      >
        <Typography variant="h3">{mediaData.node.displayName}</Typography>
        <Box
          sx={{
            display: 'flex',
            justifyContent: 'flex-end',
            alignItems: 'center',
            gap: '1rem',
          }}
        >
          <MediaEditorSubmit mediaId={mediaData.id} />
        </Box>
      </Box>
      <FieldWrapper
        displayName="Name"
        description="Name of the media"
        isShared
        isUnversioned
        id={mediaData.id + '-name'}
        name="name"
        isRequired
      >
        <TextField
          name="name"
          id={mediaData.id + '-name'}
          rules={{
            required: 'Name is required',
          }}
        />
      </FieldWrapper>
      <FieldWrapper
        displayName="Display name"
        description="Display name of the media"
        isShared
        isUnversioned
        id={mediaData.id + '-display-name'}
        name="displayName"
        isRequired
      >
        <TextField name="displayName" id={mediaData.id + '-display-name'} />
      </FieldWrapper>
      <FieldWrapper
        displayName="Description"
        name="description"
        description="Description of the media"
        isRequired={false}
        isShared
        isUnversioned
        id={mediaData.id + '-description'}
      >
        <TextArea name="description" id={mediaData.id + '-description'} />
      </FieldWrapper>
      <FieldWrapper
        displayName="Sort Order"
        name="sortOrder"
        description="Ascending order"
        isRequired={true}
        isShared
        isUnversioned
        id={mediaData.id + '-sort_order'}
      >
        <NumberInput name="sortOrder" id={mediaData.id + '-sort_order'} />
      </FieldWrapper>

      <MediaUpdater />
    </FormContainer>
  );
}

function MediaUpdater(): JSX.Element {
  const { node } = useNodeContext();
  const { control, setValue } = useFormContext();
  const [assetId, publicId, secureUrl, version, height, width] = useWatch({
    control,
    name: ['assetId', 'publicId', 'secureUrl', 'version', 'height', 'width'],
  });

  const handleUploaded = (result: CloudinaryUploadResult | undefined) => {
    if (!result) return;

    if (assetId !== result.asset_id) {
      setValue('assetId', result.asset_id, {
        shouldDirty: true,
      });
    }

    if (publicId !== result.public_id) {
      setValue('publicId', result.public_id, {
        shouldDirty: true,
      });
    }

    if (secureUrl !== result.secure_url) {
      setValue('secureUrl', result.secure_url, {
        shouldDirty: true,
      });
    }

    if (version !== result.version) {
      setValue('version', result.version, {
        shouldDirty: true,
      });
    }

    if (height !== result.height) {
      setValue('height', result.height, {
        shouldDirty: true,
      });
    }

    if (width !== result.width) {
      setValue('width', result.width, {
        shouldDirty: true,
      });
    }
  };

  return (
    <Stack spacing={1} sx={{ mt: 3 }}>
      <Typography variant="subtitle1">Asset</Typography>
      <Typography variant="body2">Asset ID: {assetId}</Typography>
      <Typography variant="body2">Public ID: {publicId}</Typography>
      <Typography variant="body2">Version: {version}</Typography>
      <Button
        variant="text"
        disableRipple
        endIcon={<LaunchIcon sx={{ fontSize: '0.875rem !important' }} />}
        href={secureUrl}
        target="_blank"
        sx={{
          padding: 0,
          minWidth: 0,
          width: 'fit-content',
          color: 'primary.main',
          '&:hover': {
            backgroundColor: 'transparent',
            textDecoration: 'underline',
            '& .MuiButton-endIcon': {
              transform: 'translate(1px, -1px)',
            },
          },
          '& .MuiButton-endIcon': {
            transition: 'transform 0.2s ease-in-out',
            marginLeft: '6px',
          },
        }}
      >
        Secure URL
      </Button>

      <GetLatestImage
        version={version}
        assetId={assetId}
        publicId={publicId}
        height={height}
        width={width}
      />
      <MediaUploadWidget
        onUploaded={handleUploaded}
        isUpdate
        publicId={publicId}
        nodeId={node?.id}
      />
    </Stack>
  );
}

const GetLatestImage = memo(function GetLatestImage({
  version,
  publicId,
  assetId,
  height,
  width,
}: {
  version: number;
  publicId?: string;
  assetId?: string;
  height?: number;
  width?: number;
}) {
  return (
    <>
      {publicId && (
        <CldImage
          key={version}
          version={version}
          src={publicId}
          alt={assetId ?? 'Media asset'}
          width={width ?? 600}
          height={height ?? 400}
          sizes="(max-width: 768px) 100vw, 50vw"
          style={{ maxWidth: '100%', maxHeight: '40vh', objectFit: 'contain' }}
        />
      )}
    </>
  );
});

function FormSkeleton() {
  return (
    <Box sx={{ width: '100%' }}>
      {/* Top Header Bar */}
      <Box
        sx={{
          display: 'flex',
          justifyContent: 'space-between',
          alignItems: 'center',
          width: '100%',
          marginBottom: '2rem',
        }}
      >
        {/* Title (matches variant="h3") */}
        <Skeleton variant="text" width="25%" height={48} />

        {/* MediaEditorSubmit Button */}
        <Box
          sx={{
            display: 'flex',
            justify: 'flex-end',
            alignItems: 'center',
            gap: '1rem',
          }}
        >
          <Skeleton variant="rounded" width={120} height={36} />
          <Skeleton variant="rounded" width={120} height={36} />
        </Box>
      </Box>

      {/* FieldWrappers Stack */}
      <Stack spacing={3}>
        {/* Name */}
        <FieldWrapperSkeleton labelWidth="60px" descWidth="140px" inputHeight={56} />
        {/* Display Name */}
        <FieldWrapperSkeleton labelWidth="100px" descWidth="170px" inputHeight={56} />
        {/* Description (TextArea) */}
        <FieldWrapperSkeleton labelWidth="90px" descWidth="150px" inputHeight={112} />
        {/* Sort Order */}
        <FieldWrapperSkeleton labelWidth="80px" descWidth="110px" inputHeight={56} />
      </Stack>

      {/* MediaUpdater Skeleton */}
      <Stack spacing={1} sx={{ mt: 3 }}>
        {/* Section Subtitle */}
        <Skeleton variant="text" width="60px" height={28} />

        {/* Metadata Details (Asset ID, Public ID, Secure URL link) */}
        <Skeleton variant="text" width="220px" height={20} />
        <Skeleton variant="text" width="180px" height={20} />
        <Skeleton variant="text" width="100px" height={20} />

        {/* GetLatestImage Preview Placeholder (600x400 aspect ratio) */}
        <Skeleton variant="rounded" width="100%" height={300} sx={{ maxHeight: '40vh', my: 1 }} />

        {/* MediaUploadWidget Button */}
        <Skeleton variant="rounded" width={140} height={40} />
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
