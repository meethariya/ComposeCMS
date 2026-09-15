'use client';

import { CloudinaryUploadResult, useMediaUpload } from '@/hooks/useMediaUpload';
import Button from '@mui/material/Button';

type MediaUploadWidgetProps = {
  onUploaded: (result: CloudinaryUploadResult | undefined) => void;
};

export default function MediaUploadWidget({ onUploaded }: MediaUploadWidgetProps) {
  const { upload, loading } = useMediaUpload();

  const handleChange = async (event: React.ChangeEvent<HTMLInputElement>) => {
    const file = event.target.files?.[0];

    if (!file) return;

    const result = await upload(file);

    onUploaded(result);
  };

  return (
    <Button
      component="label"
      disabled={loading}
      sx={{ height: 'fit-content', width: 'fit-content' }}
    >
      {loading ? 'Loading' : 'Upload asset'}
      <input hidden type="file" onChange={handleChange} />
    </Button>
  );
}
