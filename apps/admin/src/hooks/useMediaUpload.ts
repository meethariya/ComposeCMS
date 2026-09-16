import {
  CreateMediaUploadSignatureDocument,
  UpdateMediaUploadSignatureDocument,
} from '@/graphql/mutations/mediaMutations.generated';
import { showError } from '@/utils/snackbar';
import { useMutation } from '@apollo/client/react';
import { useCallback, useState } from 'react';

export interface CloudinaryUploadResult {
  asset_id: string;
  public_id: string;
  secure_url: string;
  version: number;
  resource_type: string;
  format: string;
  bytes: number;
  width?: number;
  height?: number;
}

export function useMediaUpload() {
  const [uploading, setUploading] = useState<boolean>(false);
  const [createUploadSignature, { loading: signatureLoading }] = useMutation(
    CreateMediaUploadSignatureDocument
  );
  const [updateUploadSignature, { loading: updateSignatureLoading }] = useMutation(
    UpdateMediaUploadSignatureDocument
  );
  const loading = uploading || signatureLoading || updateSignatureLoading;

  const upload = useCallback(
    async (file: File): Promise<CloudinaryUploadResult | undefined> => {
      const results = await createUploadSignature();

      if (results.error || !results.data || !results.data.createMediaUploadSignature) {
        showError(results.error ?? 'Unexpected error while generating signature.');
        return;
      }

      const { timestamp, signature, apiKey, cloudName, folder } =
        results.data.createMediaUploadSignature;

      const formData = new FormData();

      formData.append('file', file);
      formData.append('api_key', apiKey);
      formData.append('timestamp', String(timestamp));
      formData.append('signature', signature);

      formData.append('folder', folder);
      try {
        setUploading(true);
        const response = await fetch(`https://api.cloudinary.com/v1_1/${cloudName}/image/upload`, {
          method: 'POST',
          body: formData,
        });

        const result = await response.json();

        if (!response.ok) {
          showError(result?.error?.message ?? 'Cloudinary upload failed.');
          return;
        }

        return result as CloudinaryUploadResult;
      } catch (error) {
        showError(error);
      } finally {
        setUploading(false);
      }
      return;
    },
    [createUploadSignature]
  );

  const update = useCallback(
    async (
      file: File,
      publicId: string,
      nodeId?: string
    ): Promise<CloudinaryUploadResult | undefined> => {
      if (!nodeId) {
        showError('NodeId is required for updating');
        return;
      }

      const results = await updateUploadSignature({
        variables: {
          nodeId,
        },
      });

      if (results.error || !results.data || !results.data.updateMediaUploadSignature) {
        showError(results.error ?? 'Unexpected error while generating signature.');
        return;
      }

      const { timestamp, signature, apiKey, cloudName } = results.data.updateMediaUploadSignature;

      const formData = new FormData();

      formData.append('timestamp', String(timestamp));
      formData.append('public_id', publicId);
      formData.append('overwrite', 'true');
      formData.append('invalidate', 'true');

      formData.append('file', file);
      formData.append('api_key', apiKey);
      formData.append('signature', signature);

      try {
        setUploading(true);
        const response = await fetch(`https://api.cloudinary.com/v1_1/${cloudName}/image/upload`, {
          method: 'POST',
          body: formData,
        });

        const result = await response.json();

        if (!response.ok) {
          showError(result?.error?.message ?? 'Cloudinary upload failed.');
          return;
        }

        return result as CloudinaryUploadResult;
      } catch (error) {
        showError(error);
      } finally {
        setUploading(false);
      }
      return;
    },
    [updateUploadSignature]
  );

  return {
    upload,
    update,
    loading,
  };
}
