'use client';

import { CloudinaryUploadResult, useMediaUpload } from '@/hooks/useMediaUpload';
import Button from '@mui/material/Button';

type MediaUploadWidgetProps = {
  onUploaded: (result: CloudinaryUploadResult | undefined) => void;
  isUpdate?: boolean;
  publicId?: string;
  nodeId?: string;
};

export default function MediaUploadWidget({
  onUploaded,
  isUpdate = false,
  publicId,
  nodeId,
}: MediaUploadWidgetProps) {
  const { upload, update, loading } = useMediaUpload();

  const handleChange = async (event: React.ChangeEvent<HTMLInputElement>) => {
    const file = event.target.files?.[0];

    if (!file) return;

    const result = isUpdate ? await update(file, publicId ?? '', nodeId) : await upload(file);

    onUploaded(result);
  };

  return (
    <Button
      component="label"
      disabled={loading}
      sx={{ height: 'fit-content', width: 'fit-content' }}
    >
      {loading ? 'Loading' : isUpdate ? 'Update asset' : 'Upload asset'}
      <input hidden type="file" onChange={handleChange} />
    </Button>
  );
}
